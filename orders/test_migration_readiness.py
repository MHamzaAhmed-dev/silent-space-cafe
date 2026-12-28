from decimal import Decimal
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from menu.models import MenuItem
from orders.models import DineInOrder, OrderLine, ServiceLocation
from silent_space.storage import SupabaseStorage


class MigrationReadinessTests(TestCase):
    def setUp(self):
        self.item1 = MenuItem.objects.create(slug='rose-latte', name='Rose Latte', price=Decimal('1500.00'), active=True)
        self.item2 = MenuItem.objects.create(slug='bubble-shot', name='Bubble Shot', price=Decimal('1000.00'), active=True)
        self.inactive = MenuItem.objects.create(slug='archived-tea', name='Archived Tea', price=Decimal('700.00'), active=False)
        self.staff = get_user_model().objects.create_superuser('opsadmin', 'ops@example.test', 'StrongPass123!')

    def test_health_endpoint_ok(self):
        response = self.client.get(reverse('core:health'))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['status'], 'ok')
        self.assertEqual(data['database'], 'ok')
        self.assertNotIn('SECRET', response.content.decode())

    def test_buy_now_preserves_existing_bag_items(self):
        self.client.post(reverse('orders:bag_change', args=[self.item1.pk, 'add']))
        resp = self.client.post(reverse('orders:bag_change', args=[self.item2.pk, 'buy']))
        self.assertRedirects(resp, reverse('orders:bag'))
        bag = self.client.session['bag']
        self.assertEqual(bag[str(self.item1.pk)], 1)
        self.assertEqual(bag[str(self.item2.pk)], 1)

    def test_buy_now_rejects_unavailable_item(self):
        resp = self.client.post(reverse('orders:bag_change', args=[self.inactive.pk, 'buy']))
        self.assertRedirects(resp, reverse('orders:bag'))
        self.assertNotIn(str(self.inactive.pk), self.client.session.get('bag', {}))

    def test_receipt_status_endpoint_is_non_sensitive(self):
        location = ServiceLocation.objects.create(label='Quiet Corner 1')
        order = DineInOrder.objects.create(
            submission_key=uuid4(),
            location=location,
            location_label=location.label,
            customer_name='Private Customer',
            phone='03001234567',
            street_address='Secret Street 99',
            total=Decimal('1500.00'),
            payment_method='cash',
            payment_status='unpaid',
        )
        OrderLine.objects.create(order=order, name=self.item1.name, unit_price=self.item1.price, quantity=1)
        resp = self.client.get(reverse('orders:receipt_status', args=[order.reference]))
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body['status'], 'received')
        self.assertEqual(body['payment_status'], 'unpaid')
        raw = resp.content.decode()
        self.assertNotIn('03001234567', raw)
        self.assertNotIn('Secret Street 99', raw)
        self.assertNotIn('Private Customer', raw)

    def test_staff_overview_displays_live_database_kpis(self):
        DineInOrder.objects.create(
            submission_key=uuid4(),
            fulfilment='pickup',
            location_label='Pickup',
            total=Decimal('1500.00'),
            payment_method='jazzcash',
            payment_status='paid',
            status='completed',
        )
        DineInOrder.objects.create(
            submission_key=uuid4(),
            fulfilment='delivery',
            location_label='Clifton',
            total=Decimal('2100.00'),
            payment_method='cod',
            payment_status='unpaid',
            status='received',
        )
        self.client.force_login(self.staff)
        resp = self.client.get(reverse('staff:overview'))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context['total_orders_count'], 2)
        self.assertEqual(resp.context['completed_count'], 1)
        # Only PAID orders count as collected sales (PKR 1500, NOT PKR 3600).
        self.assertEqual(resp.context['total_paid_sales'], Decimal('1500.00'))
        self.assertEqual(resp.context['menu_active_count'], 2)
        self.assertEqual(resp.context['menu_total_count'], 3)

    def test_supabase_storage_public_url_never_leaks_key(self):
        storage = SupabaseStorage(
            supabase_url='https://example.supabase.co',
            service_key='super-secret-service-key',
            bucket='silent-space-media',
        )
        url = storage.url('menu/products/rose.webp')
        self.assertEqual(url, 'https://example.supabase.co/storage/v1/object/public/silent-space-media/menu/products/rose.webp')
        self.assertNotIn('super-secret-service-key', url)

    def test_csrf_enforced_on_staff_login(self):
        from django.test import Client
        csrf_client = Client(enforce_csrf_checks=True)
        get_resp = csrf_client.get(reverse('staff:login'))
        self.assertEqual(get_resp.status_code, 200)
        self.assertIn('csrftoken', get_resp.cookies)
        bad_post = csrf_client.post(reverse('staff:login'), {'username': 'opsadmin', 'password': 'StrongPass123!'})
        self.assertEqual(bad_post.status_code, 403)
        token = get_resp.cookies['csrftoken'].value
        good_post = csrf_client.post(
            reverse('staff:login'),
            {'username': 'opsadmin', 'password': 'StrongPass123!', 'csrfmiddlewaretoken': token},
            follow=False,
        )
        self.assertEqual(good_post.status_code, 302)
        self.assertEqual(good_post.url, reverse('staff:overview'))
