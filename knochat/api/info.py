from flask_appbuilder.api import expose, BaseApi
import json
class InfoRestApi(BaseApi):
    route_base = '/v1/'

    @expose("/info", methods=['GET'])
    def info(self):
        sys_info = {
            "version": '0.0.1-20250419',
            "status": 'Development'
        }

        return json.dumps(sys_info)