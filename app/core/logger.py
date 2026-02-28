import logging
import sys


def get_logger(name: str = __name__):
	logger = logging.getLogger(name)
	if not logger.handlers:
		handler = logging.StreamHandler(sys.stdout)
		fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
		handler.setFormatter(fmt)
		handler.setLevel(logging.DEBUG)
		logger.addHandler(handler)
		logger.setLevel(logging.DEBUG)
	return logger


root_logger = get_logger("internal_checkin")

