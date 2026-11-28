"""A Completed sale cannot be edited or deleted through the Django admin, even by a superuser."""
from decimal import Decimal

import pytest
from django.contrib.auth.models import User
from django.forms.models import model_to_dict
from django.urls import reverse

from accounts.models import Customer
from store.models import Category, Item
from transactions.models import Sale
from transactions.services import create_sale


@pytest.fixture
def sale(db):
    category = Category.objects.create(name='Test')
    item = Item.objects.create(name='Keyboard', category=category, quantity=10, price=Decimal('100.00'))
    customer = Customer.objects.create(first_name='Ali')
    return create_sale(user=None, customer_id=customer.pk, items=[{'id': item.pk, 'quantity': 4}],
                       amount_paid=400)


@pytest.fixture
def admin_client_(client, db):
    client.force_login(User.objects.create_superuser('root_t', password='x'))
    return client


def snapshot(sale):
    """The stored sale and its lines."""
    stored = Sale.objects.get(pk=sale.pk)
    return model_to_dict(stored), list(stored.saledetail_set.values())


def test_admin_refuses_to_delete_a_completed_sale(admin_client_, sale):
    before = snapshot(sale)
    url = reverse('admin:transactions_sale_delete', args=[sale.pk])
    assert admin_client_.get(url).status_code == 403
    assert admin_client_.post(url, {'post': 'yes'}).status_code == 403
    # The bulk action on the list page is not offered either.
    admin_client_.post(reverse('admin:transactions_sale_changelist'),
                       {'action': 'delete_selected', '_selected_action': [sale.pk], 'post': 'yes'})
    assert snapshot(sale) == before


def test_admin_does_not_edit_a_completed_sale(admin_client_, sale):
    before = snapshot(sale)
    line = sale.saledetail_set.get()
    response = admin_client_.post(reverse('admin:transactions_sale_change', args=[sale.pk]), {
        'status': Sale.STATUS_VOIDED,
        'grand_total': '0.00',
        'amount_paid': '0.00',
        'saledetail_set-TOTAL_FORMS': '1',
        'saledetail_set-INITIAL_FORMS': '1',
        'saledetail_set-0-id': line.pk,
        'saledetail_set-0-sale': sale.pk,
        'saledetail_set-0-quantity': '1',
        'saledetail_set-0-DELETE': 'on',
    })
    # The form is accepted and saved (redirect), but the submitted values are ignored.
    assert response.status_code == 302
    assert before[0]['status'] == Sale.STATUS_COMPLETED
    assert snapshot(sale) == before
