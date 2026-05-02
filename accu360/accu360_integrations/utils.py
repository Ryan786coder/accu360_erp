from __future__ import unicode_literals
import daffy
from daffy import _
import base64, hashlib, hmac
from six.moves.urllib.parse import urlparse

def validate_webhooks_request(doctype,  hmac_key, secret_key='secret'):
	def innerfn(fn):
		settings = daffy.get_doc(doctype)

		if daffy.request and settings and settings.get(secret_key) and not daffy.flags.in_test:
			sig = base64.b64encode(
				hmac.new(
					settings.get(secret_key).encode('utf8'),
					daffy.request.data,
					hashlib.sha256
				).digest()
			)

			if daffy.request.data and \
				daffy.get_request_header(hmac_key) and \
				not sig == bytes(daffy.get_request_header(hmac_key).encode()):
					daffy.throw(_("Unverified Webhook Data"))
			daffy.set_user(settings.modified_by)

		return fn

	return innerfn

def get_webhook_address(connector_name, method, exclude_uri=False):
	endpoint = "accu360.accu360_integrations.connectors.{0}.{1}".format(connector_name, method)

	if exclude_uri:
		return endpoint

	try:
		url = daffy.request.url
	except RuntimeError:
		url = "http://localhost:8000"

	server_url = '{uri.scheme}://{uri.netloc}/api/method/{endpoint}'.format(uri=urlparse(url), endpoint=endpoint)

	return server_url
