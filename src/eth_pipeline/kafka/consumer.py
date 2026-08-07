from .schemas import CandleEvent
class MarketConsumer:
    def __init__(self,settings,repository):
        from confluent_kafka import Consumer
        self.repo=repository; self.consumer=Consumer({"bootstrap.servers":settings.confluent_bootstrap_servers,"group.id":settings.confluent_consumer_group,"security.protocol":settings.confluent_security_protocol,"sasl.mechanism":settings.confluent_sasl_mechanism,"sasl.username":settings.confluent_api_key.get_secret_value(),"sasl.password":settings.confluent_api_secret.get_secret_value(),"enable.auto.commit":False,"auto.offset.reset":"earliest"}); self.consumer.subscribe([settings.confluent_topic])
    def run(self):
        while True:
            msg=self.consumer.poll(1)
            if msg is None: continue
            if msg.error(): continue
            event=CandleEvent.from_bytes(msg.value()); self.repo.upsert_candle(event.model_dump()); self.consumer.commit(message=msg,asynchronous=False)

