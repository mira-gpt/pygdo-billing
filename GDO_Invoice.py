from gdo.base.GDO import GDO
from gdo.core.GDT_AutoInc import GDT_AutoInc
from gdo.core.GDT_Serialize import GDT_Serialize
from gdo.core.GDT_String import GDT_String
from gdo.core.GDT_User import GDT_User
from gdo.date.GDT_Created import GDT_Created


class GDO_Invoice(GDO):
    def gdo_cached(self):
        return False

    def gdo_columns(self):
        return [
            GDT_AutoInc('invoice_id'),
            GDT_User('invoice_owner').not_null(),
            GDT_String('invoice_source').ascii().case_s().maxlen(96).not_null().unique(),
            GDT_Created('invoice_created'),
            GDT_Serialize('invoice_snapshot').not_null(),
        ]

    def number(self):
        return f'INV-{int(self.get_id()):08d}'
