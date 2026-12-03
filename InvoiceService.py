import json
import re

from gdo.base.Application import Application
from gdo.billing.GDO_Invoice import GDO_Invoice
from gdo.billing.module_billing import module_billing


class InvoiceService:
    @staticmethod
    def identity(name, address):
        if not isinstance(name, str) or not name.strip() or len(name) > 160:
            raise ValueError('Invoice name is required')
        if not isinstance(address, str) or not address.strip() or len(address) > 2000:
            raise ValueError('Invoice address is required')
        return {'name': name.strip(), 'address': address.strip()}

    @classmethod
    def issuer(cls):
        config = module_billing.instance()
        return cls.identity(config.get_config_val('billing_issuer_name'),
                            config.get_config_val('billing_issuer_address'))

    @staticmethod
    def find(owner_id, source):
        return GDO_Invoice.table().get_by_vals({'invoice_owner': str(int(owner_id)),
                                               'invoice_source': source})

    @classmethod
    def issue(cls, owner_id, source, snapshot):
        """Create a snapshot within the source's serialized transaction."""
        if not Application.db().is_in_transaction():
            raise RuntimeError('Issuing an invoice requires a source transaction')
        owner_id = int(owner_id)
        if owner_id <= 0 or not re.fullmatch(r'[a-z][a-z0-9_-]*:[A-Za-z0-9_-]+', source) or len(source) > 96:
            raise ValueError('Invalid invoice source or owner')
        if existing := cls.find(owner_id, source):
            return existing
        payload = json.dumps(snapshot, ensure_ascii=False, allow_nan=False)
        if len(payload.encode('utf-8')) > 65535:
            raise ValueError('Invoice snapshot is too large')
        return GDO_Invoice.blank({'invoice_owner': str(owner_id), 'invoice_source': source,
                                  'invoice_snapshot': payload}).insert()
