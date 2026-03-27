import json
import os
from datetime import datetime
from models.report import TestReport
from utils.logger import get_logger

logger = get_logger(__name__)

class Reporter:
    def __init__(self, output_dir: str = "reports"):
        self.output_dir = output_dir
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def generate_report(self, report: TestReport) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"report_{timestamp}.json"
        filepath = os.path.join(self.output_dir, filename)

        try:
            from dataclasses import asdict
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(asdict(report), f, indent=4, ensure_ascii=False)
            logger.info(f"Test report generated successfully: {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Failed to write report to {filepath}: {str(e)}")
            raise
