# Publica cinco eventos únicos, uma repetição e um evento inválido.
import json,pika
from mensageria import conectar
conn,ch=conectar(); ch.confirm_delivery()
eventos=[dict(event_id=f'2191-{i}',device_id='device-2191',temperatura=65 if i==5 else 20+i) for i in range(1,6)]
eventos += [eventos[0],dict(event_id='2191-6',device_id='device-2191',temperatura='erro')]
for e in eventos:
    ch.basic_publish(exchange='',routing_key='iot-2191',body=json.dumps(e),properties=pika.BasicProperties(delivery_mode=2),mandatory=True)
    print('PUBLICADO',json.dumps(e),flush=True)
conn.close()
