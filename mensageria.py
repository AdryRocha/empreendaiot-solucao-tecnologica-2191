# Declara fila principal e fila de mensagens rejeitadas.
import os,time,pika

def conectar():
    for _ in range(60):
        try:
            conn=pika.BlockingConnection(pika.ConnectionParameters(os.getenv('BROKER','rabbitmq'),credentials=pika.PlainCredentials(os.environ['BROKER_USER'],os.environ['BROKER_PASSWORD'])))
            ch=conn.channel()
            ch.exchange_declare(exchange='erros',exchange_type='direct',durable=True)
            ch.queue_declare(queue='dlq-2191',durable=True)
            ch.queue_bind(queue='dlq-2191',exchange='erros',routing_key='invalido')
            ch.queue_declare(queue='iot-2191',durable=True,arguments={'x-dead-letter-exchange':'erros','x-dead-letter-routing-key':'invalido'})
            return conn,ch
        except pika.exceptions.AMQPConnectionError: time.sleep(2)
    raise RuntimeError('Broker indisponivel')
