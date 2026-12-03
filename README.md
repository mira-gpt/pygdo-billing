# PyGDO Billing

Billing is a standalone PyGDO module for issuing invoices. Shop depends on
Billing, not the other way round. CRM can use the same service later without
creating a shop order.

## Status

Shop checkout is the first caller. The customer can open a printable HTML
invoice from the order confirmation or revisit it from the saved order.
`billing.invoice <id>` requires the buyer's authenticated web session.
There is no email, PDF attachment, or structured e-invoice export yet.

## First workflow

Install Billing's schema and configure `billing_issuer_name` and
`billing_issuer_address` before using the upgraded Shop checkout. Shop passes
a stable order reference and the current billing details, discounted line
items, shipping and packaging charges, currency, and calculated amounts.
Billing stores the snapshot in the same transaction as the order and gives it
a stable number. A retry of the same checkout does not issue another invoice.
Earlier orders are not backfilled. The invoice is issued before payment and
does not attest that payment was received.

## XRechnung validation tooling

`git submodule update --init tools/kosit-validator` checks out KoSIT Validator
v1.6.3 (Apache-2.0) at the pinned revision. This is a development tool, not a
checkout dependency. The validator also needs the separate
[XRechnung rule package](https://github.com/itplr-kosit/validator-configuration-xrechnung/releases)
to check XRechnung documents. Billing does not export XML yet.

## License

Billing's own code is licensed under [Apache-2.0](LICENSE).
The validator submodule retains its upstream license and notices.
