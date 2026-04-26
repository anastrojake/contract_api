class ContractNotFound(Exception):
    pass


class CancellationWindowExpired(Exception):
    pass


class NoRefundableAmount(Exception):
    pass


class ContractLockConflict(Exception):
    pass

class ReprocessInvalid(Exception):
    pass