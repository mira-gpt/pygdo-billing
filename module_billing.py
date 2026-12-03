from gdo.base.GDO_Module import GDO_Module
from gdo.billing.GDO_Invoice import GDO_Invoice
from gdo.core.GDT_String import GDT_String
from gdo.core.GDT_Text import GDT_Text


class module_billing(GDO_Module):
    """Invoice services shared by PyGDO modules."""

    def gdo_dependencies(self):
        return ['user', 'date', 'message']

    def gdo_classes(self):
        return [GDO_Invoice]

    def gdo_module_config(self):
        return [GDT_String('billing_issuer_name').maxlen(160),
                GDT_Text('billing_issuer_address').maxlen(2000)]
