import logging, re, sys, time
class UTCFormatter(logging.Formatter):
    converter = time.gmtime
    def format(self, record):
        text = super().format(record)
        return re.sub(r"(?i)(password|secret|api[_-]?key)=([^\s&]+)", r"\1=***", text)
def configure_logging(component: str, level: str = "INFO") -> logging.Logger:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(UTCFormatter("%(asctime)sZ component=%(name)s level=%(levelname)s %(message)s", "%Y-%m-%dT%H:%M:%S"))
    logger = logging.getLogger(component); logger.handlers[:] = [handler]; logger.setLevel(level); logger.propagate = False
    return logger
