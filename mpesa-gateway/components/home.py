import pyweber as pw
from api.api import MpesaGateWay

mpesa_gateway = MpesaGateWay()

class Field(pw.Element):
    def __init__(self, label: str, input: pw.Input):
        super().__init__(tag='div', classes=['field'])
        self.childs = [
            pw.Label(content=label, classes=['label']),
            input
        ]

class Header(pw.Element):
    def __init__(self):
        super().__init__(tag='div', classes=['header-form'])
        self.childs = [
            pw.Element(
                tag='div',
                classes=['header-icon'],
                content='MP'
            ),
            pw.Element(
                tag='div',
                classes=['header-title'],
                content='M-Pesa Gateway Payment'
            ),
            pw.Element(
                tag='div',
                classes=['header-text'],
                content='Receive payments from your customers easily and quickly'
            )
        ]

class Form(pw.Element):
    def __init__(self):
        super().__init__(tag='form', id='payment-form')
        self.childs = [
            Field(
                label='Phone Number',
                input=pw.InputText(
                    name='number',
                    placeholder='258 8X XXX XXXX',
                    classes=['input', 'input-number']
                )
            ),
            Field(
                label='Amount (MZN)',
                input=pw.InputText(
                    name='amount',
                    placeholder='MZN 5000.00',
                    classes=['input', 'input-amount'],
                )
            ),
            Field(
                label='Bill ID',
                input=pw.InputText(
                    name='bill-id',
                    placeholder='reference-id',
                    classes=['input', 'input-reference']
                )
            ),
            pw.InputButton(
                name='btn-pay',
                classes=['btn'],
                value='Pay',
                onclick=self.pay
            )
        ]
    
    def pay(self, e: pw.EventHandler):
        phone_number = e.template.querySelector('.input-number')
        amount = e.template.querySelector('.input-amount')
        reference = e.template.querySelector('.input-reference')

        response = mpesa_gateway.c2b(
            phone_number=phone_number.value,
            amount=float(amount.value),
            description=reference.value
        )

        pw.PrintLine(response)

        phone_number.value = ''
        amount.value = ''
        reference.value = ''

        e.update()

class Content(pw.Element):
    def __init__(self):
        super().__init__(tag='div', classes=['content'])
        self.childs = [
            Header(),
            Form()
        ]

class Home(pw.Template):
    def __init__(self):
        super().__init__(template='')
        self.head.add_child(pw.Style(href='../static/style.css'))
        self.body.childs = [
            pw.Element(
                tag='main',
                childs=[
                    Content()
                ]
            )
        ]