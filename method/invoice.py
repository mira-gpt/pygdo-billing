from html import escape

from gdo.base.Application import Application
from gdo.base.Method import Method
from gdo.base.Trans import t
from gdo.billing.GDO_Invoice import GDO_Invoice
from gdo.core.GDT_UInt import GDT_UInt
from gdo.message.GDT_HTML import GDT_HTML


def render_invoice(row):
    snapshot = row.gdo_value('invoice_snapshot')
    currency = escape(snapshot['currency'])

    def party(key):
        record = snapshot[key]
        fields = [record[k] for k in ('name', 'address', 'country', 'registration') if record.get(k)]
        return '<br>'.join(escape(field).replace('\n', '<br>') for field in fields)

    html = [f'<article><h1>{t("mt_billing_invoice")} {row.number()}</h1>',
            f'<p>{escape(row.gdo_val("invoice_created"))} UTC</p>',
            f'<p><strong>{t("billing_from")}</strong><br>{party("issuer")}</p>',
            f'<p><strong>{t("billing_to")}</strong><br>{party("recipient")}</p>',
            f'<table><caption>{currency}</caption><thead><tr>',
            *(f'<th scope="col">{t("billing_col_" + key)}</th>'
              for key in ('name', 'quantity', 'unit_price', 'discount', 'tax', 'total')),
            '</tr></thead><tbody>']
    for line in snapshot['lines']:
        html.extend(('<tr>', *(f'<td>{escape(str(line[key]))}</td>'
                               for key in ('name', 'quantity', 'unit_price', 'discount', 'tax', 'total')), '</tr>'))
    html.append('</tbody></table><dl>')
    for key in ('subtotal', 'discount', 'tax', 'total'):
        html.append(f'<dt>{t("billing_col_" + key)}</dt><dd>{escape(snapshot[key])} {currency}</dd>')
    html.append(f'</dl><p>{t("billing_not_payment_confirmation")}</p></article>')
    return ''.join(html)


class invoice(Method):
    def gdo_connectors(self):
        return 'web'

    def gdo_needs_authentication(self):
        return True

    def gdo_in_channels(self):
        return False

    def gdo_parameters(self):
        return [GDT_UInt('id').min(1).not_null().positional()]

    def gdo_execute(self):
        Application.header('Cache-Control', 'private, no-store')
        owner = str(self._env_user.get_id())
        if not owner.isdecimal() or int(owner) < 1:
            return self.err('billing_invoice_unavailable')
        row = GDO_Invoice.table().get_by_vals({'invoice_id': self.param_val('id'),
                                             'invoice_owner': owner})
        if row is None:
            return self.err('billing_invoice_unavailable')
        return GDT_HTML().html(render_invoice(row))
