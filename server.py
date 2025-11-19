from knochat.app import create_app
import argparse
from waitress import serve
from configs import log

app = create_app()

parser = argparse.ArgumentParser(description='KnoChat API.')

# Required positional argument
parser.add_argument('-p', '--port', type=int, default=4444, help='Listening port')
parser.add_argument('-hh', '--host', type=str, default='0.0.0.0', help='Listening IP')
parser.add_argument('-d', '--debug', type=int, default=1, help='Debug mode')

args = parser.parse_args()

log.debug(f'Arguments port={args.port}, host={args.host}, debug={args.debug}')
if args.debug:
    log.info('Start server api with debug model.')
    app.run(host=args.host, port=args.port, debug=False)
else:
    log.debug('Start server api with production model.')
    serve(app, host=args.host, port=args.port)