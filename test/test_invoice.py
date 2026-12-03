import unittest
from unittest.mock import Mock, patch

from gdo.base.Application import Application
from gdo.base.Render import Mode
from gdo.billing.GDO_Invoice import GDO_Invoice
from gdo.billing.InvoiceService import InvoiceService
from gdo.billing.method.invoice import invoice, render_invoice


class InvoiceTest(unittest.TestCase):
    def test_invoice_view_scopes_lookup_to_customer_and_disables_caching(self):
        Application.mode(Mode.render_html)
        view = invoice()
        view._env_user = Mock()
        view._env_user.get_id.return_value = '8'
        view.param_val = Mock(return_value='27')
        view.err = Mock()
        with patch.object(Application, 'header') as header, patch.object(GDO_Invoice, 'table') as table:
            table.return_value.get_by_vals.return_value = None
            view.gdo_execute()
        self.assertTrue(view.gdo_needs_authentication())
        self.assertEqual('web', view.gdo_connectors())
        table.return_value.get_by_vals.assert_called_once_with({'invoice_owner': '8', 'invoice_id': '27'})
        view.err.assert_called_once_with('billing_invoice_unavailable')
        header.assert_called_once_with('Cache-Control', 'private, no-store')

    def test_render_uses_saved_snapshot_and_escapes_text(self):
        row = Mock()
        row.number.return_value = 'INV-00000027'
        row.gdo_val.return_value = '2026-12-03 10:45:00'
        row.gdo_value.return_value = {
            'issuer': {'name': '<Issuer>', 'address': 'Street 1', 'registration': 'REG'},
            'recipient': {'name': '<Recipient>', 'address': 'Street 2\nTown'},
            'lines': [{'name': '<script>bad</script>', 'quantity': 1, 'unit_price': '10.00',
                       'discount': '0.00', 'tax': '2.00', 'total': '12.00'}],
            'currency': 'EUR', 'subtotal': '10.00', 'discount': '0.00', 'tax': '2.00', 'total': '12.00',
        }
        with patch('gdo.billing.method.invoice.t', side_effect=lambda key: key):
            html = render_invoice(row)
        self.assertIn('INV-00000027', html)
        self.assertIn('12.00 EUR', html)
        self.assertIn('Street 2<br>Town', html)
        self.assertIn('&lt;Recipient&gt;', html)
        self.assertNotIn('<script>', html)

    def test_issue_requires_transaction_and_reuses_source(self):
        with patch.object(Application, 'db') as database, patch.object(InvoiceService, 'find') as find, \
                patch.object(GDO_Invoice, 'blank') as blank:
            database.return_value.is_in_transaction.return_value = False
            with self.assertRaises(RuntimeError):
                InvoiceService.issue(8, 'shop:12', {})
            database.return_value.is_in_transaction.return_value = True
            self.assertIs(find.return_value, InvoiceService.issue(8, 'shop:12', {}))
            blank.assert_not_called()
            find.return_value = None
            self.assertIs(blank.return_value.insert.return_value,
                          InvoiceService.issue(8, 'shop:12', {'total': '12.00'}))
            blank.assert_called_once_with({'invoice_owner': '8', 'invoice_source': 'shop:12',
                                           'invoice_snapshot': '{"total": "12.00"}'})
