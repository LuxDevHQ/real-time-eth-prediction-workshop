from .schemas import CandleEvent
class MarketProducer:
    def __init__(self,settings):
        from confluent_kafka import Producer
        self.topic=settings.confluent_topic
        self.client=Producer({"bootstrap.servers":settings.confluent_bootstrap_servers,"security.protocol":settings.confluent_security_protocol,"sasl.mechanism":settings.confluent_sasl_mechanism,"sasl.username":settings.confluent_api_key.get_secret_value(),"sasl.password":settings.confluent_api_secret.get_secret_value(),"enable.idempotence":True,"acks":"all"})
    def publish(self,event):
        validated=CandleEvent.model_validate(event)
        self.client.produce(self.topic,key=validated.symbol,value=validated.to_bytes(),on_delivery=self._delivery); self.client.poll(0)
    @staticmethod
    def _delivery(err,msg):
        if err: raise RuntimeError(f"Kafka delivery failed: {err}")
    def close(self):
        if self.client.flush(15): raise RuntimeError("Kafka messages remained after flush")

