import requests
import json
from Crypto.Cipher import PKCS1_v1_5
from Crypto.PublicKey import RSA
from base64 import b64decode, b64encode
from dataclasses import dataclass

from typing import Any

@dataclass
class Response:
    response_code: str
    response_description: str
    transation_id: str
    conversion_id: str
    thirdparty_reference: str
    status_code: str

class Constants:
    host: str = 'api.sandbox.vm.co.mz'
    api_key: str = 'kcfuvevbno0q9dc3g75tqgme40rweaox'
    public_key: str = 'MIICIjANBgkqhkiG9w0BAQEFAAOCAg8AMIICCgKCAgEAmptSWqV7cGUUJJhUBxsMLonux24u+FoTlrb+4Kgc6092JIszmI1QUoMohaDDXSVueXx6IXwYGsjjWY32HGXj1iQhkALXfObJ4DqXn5h6E8y5/xQYNAyd5bpN5Z8r892B6toGzZQVB7qtebH4apDjmvTi5FGZVjVYxalyyQkj4uQbbRQjgCkubSi45Xl4CGtLqZztsKssWz3mcKncgTnq3DHGYYEYiKq0xIj100LGbnvNz20Sgqmw/cH+Bua4GJsWYLEqf/h/yiMgiBbxFxsnwZl0im5vXDlwKPw+QnO2fscDhxZFAwV06bgG0oEoWm9FnjMsfvwm0rUNYFlZ+TOtCEhmhtFp+Tsx9jPCuOd5h2emGdSKD8A6jtwhNa7oQ8RtLEEqwAn44orENa1ibOkxMiiiFpmmJkwgZPOG/zMCjXIrrhDWTDUOZaPx/lEQoInJoE2i43VN/HTGCCw8dKQAwg0jsEXau5ixD0GUothqvuX3B9taoeoFAIvUPEq35YulprMM7ThdKodSHvhnwKG82dCsodRwY428kg2xM/UjiTENog4B6zzZfPhMxFlOSFX4MnrqkAS+8Jamhy1GgoHkEMrsT5+/ofjCx0HjKbT5NuA2V/lmzgJLl3jIERadLzuTYnKGWxVJcGLkWXlEPYLbiaKzbJb2sYxt+Kt5OxQqC1MCAwEAAQ=='

class C2BData:
    port: int = 18352
    path: str = '/ipg/v1x/c2bPayment/singleStage/'

class B2CData:
    port: int = 18345
    path: str = '/ipg/v1x/b2cPayment/'

class B2BData:
    port: int = 18349
    path: str = '/ipg/v1x/b2bPayment/'

class ReversalData:
    port: int = 18354
    path: str = '/ipg/v1x/reversal/'

class MpesaGateWay:
    def __init__(
        self,
        host: str = None,
        public_key: str = None,
        api_key: str = None
    ):
        self.host = host or Constants.host
        self.api_key = api_key or Constants.api_key
        self.public_key = public_key or Constants.public_key
    
    def url(self, port: int, path: str): return f'https://{self.host}:{port}{path}'

    def json_to_dict(self, data: str) -> dict[str, Any]: return json.loads(data)
    
    def get_token(self):
        key_der = b64decode(self.public_key)
        key_pub = RSA.importKey(key_der)
        cipher = PKCS1_v1_5.new(key_pub)
        return b64encode(cipher.encrypt(self.api_key.encode('ascii'))).decode('utf-8')
    
    def format_phone_number(self, phone_number: str):
        phone_number = phone_number.strip().replace(' ', '')

        if '258' not in phone_number.strip():
            phone_number = '258' + phone_number.strip()

        return phone_number
    
    def headers(self):
        return {
            'Authorization': f'Bearer {self.get_token()}',
            'Content-Type': 'application/json',
            'Origin': '*'
        }
    
    def get_response(self, response: dict[str, Any], status_code: int):
        return Response(
            response_code=response['output_ResponseCode'],
            response_description=response['output_ResponseDesc'],
            transation_id=response['output_TransactionID'],
            conversion_id=response['output_ConversationID'],
            thirdparty_reference=response['output_ThirdPartyReference'],
            status_code=status_code
        )

    def c2b(
        self,
        phone_number: str,
        amount: float,
        description: str
    ):
        
        phone_number = self.format_phone_number(phone_number)

        self.data = {
            'input_TransactionReference': description,
            'input_CustomerMSISDN': phone_number,
            'input_Amount': amount,
            'input_ThirdPartyReference': 'PYWEBER',
            'input_ServiceProviderCode': '171717'
        }

        response = requests.post(
            url=self.url(C2BData.port, C2BData.path),
            headers=self.headers(),
            json=self.data
        )

        return self.get_response(
            response=self.json_to_dict(response.text),
            status_code=response.status_code
        )

    def b2c(
        self,
        phone_number: str,
        amount: float,
        description: str
    ):
        phone_number = self.format_phone_number(phone_number)

        self.data = {
            'input_TransactionReference': description,
            'input_CustomerMSISDN': phone_number,
            'input_Amount': amount,
            'input_ThirdPartyReference': 'PYWEBER',
            'input_ServiceProviderCode': '171717'
        }

        response = requests.post(
            url=self.url(B2CData.port, B2CData.path),
            json=self.data,
            headers=self.headers()
        )

        return self.get_response(
            response_code=self.json_to_dict(response.text),
            status_code=response.status_code
        )

    def b2b(
        self,
        business_code: int,
        amount: str,
        description: str
    ):
        self.data = {
            "input_TransactionReference": description,
            "input_Amount": amount,
            "input_ThirdPartyReference": "PYWEBER",
            "input_PrimaryPartyCode": "171717",
            "input_ReceiverPartyCode": business_code
        }

        response = requests.post(
            url=self.url(B2BData.port, B2BData.path),
            json=self.data,
            headers=self.headers()
        )

        return self.get_response(
            response=self.json_to_dict(response.text),
            status_code=response.status_code
        )
    
    def reversal(
        self,
        transation_id: str,
        amount: float
    ):
        self.data = {
            "input_TransactionID": transation_id,
            "input_SecurityCredential": "Mpesa2019",
            "input_InitiatorIdentifier": "MPesa2018",
            "input_ThirdPartyReference": "PYWEBER",
            "input_ServiceProviderCode": "171717",
            "input_ReversalAmount": amount
        }

        response = requests.post(
            url=self.url(ReversalData.port, ReversalData.path),
            json=self.data,
            headers=self.headers
        )

        return self.get_response(
            response=self.json_to_dict(response.text),
            status_code=response.status_code
        )