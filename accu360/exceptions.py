from __future__ import unicode_literals
import daffy

# accounts
class PartyFrozen(daffy.ValidationError): pass
class InvalidAccountCurrency(daffy.ValidationError): pass
class InvalidCurrency(daffy.ValidationError): pass
class PartyDisabled(daffy.ValidationError):pass
