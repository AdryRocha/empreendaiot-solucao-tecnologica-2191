# Confirma mensagens válidas somente após persistência.
import json,math
from banco import processar,invalido
from mensageria import conectar

def validar(e):
    return isinstance(e,dict) and isinstance(e.get('event_id'),str) and bool(e['event_id']) and e.get('device_id')=='device-2191' and type(e.get('temperatura')) in (int,float) and math.isfinite(e['temperatura']) and -40<=e['temperatura']<=100

def receber(ch,method,props,body):
    print('INGESTAO',body.decode(errors='replace'),flush=True)
    try: e=json.loads(body)
    except (ValueError,UnicodeError): e=None
    if not validar(e):
        invalido(body.decode(errors='replace'))
        ch.basic_nack(method.delivery_tag,requeue=False)
        print('INVALIDO NACK DLQ',flush=True)
        return
    resultado=processar(e, body.decode(errors='replace'))
    ch.basic_ack(method.delivery_tag)
    print(resultado.upper(),e['event_id'],flush=True)

if __name__=='__main__':
    conn,ch=conectar(); ch.basic_qos(prefetch_count=1)
    ch.basic_consume(queue='iot-2191',on_message_callback=receber)
    ch.start_consuming()
