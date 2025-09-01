import logging
import json
from datetime import datetime
from opentelemetry import trace

class JsonFormatter(logging.Formatter):
    def format(self, record):
        trace_id = span_id = None
        try:
            span = trace.get_current_span()
            ctx = span.get_span_context()
            if ctx and ctx.is_valid:
                trace_id = f"{ctx.trace_id:032x}"
                span_id = f"{ctx.span_id:016x}"
        except Exception:
            pass

        payload = {
            "@timestamp": datetime.utcnow().isoformat(timespec="milliseconds") + "Z",
            "@log.level": record.levelname.lower(),
            "log.logger": record.name,
            "message": record.getMessage(),
        }

        if trace_id:
            payload.setdefault("trace", {})["id"] = trace_id
        
        if span_id:
            payload.setdefault("span", {})["id"] = span_id

        return json.dumps(payload, ensure_ascii=False)
    
logger = logging.getLogger("falcon_app")
logger.setLevel(logging.INFO)

handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logger.addHandler(handler)