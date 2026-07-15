from uuid import UUID


class PaymentNotFoundError(Exception):
    def __init__(self, payment_id: UUID):
        super().__init__(f'Платёж {payment_id} не найден.')


class PaymentAlreadyExistsError(Exception):
    def __init__(self):
        super().__init__('Платёж уже существует.')


class PaymentProcessingError(Exception):
    def __init__(self, payment_id: UUID):
        super().__init__(f'Ошибка обработки платежа {payment_id}.')
