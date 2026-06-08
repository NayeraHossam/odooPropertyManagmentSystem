import json
from urllib.parse import parse_qs

from odoo import http
from odoo.http import request

class PropertyApi(http.Controller):
    @http.route("/v1/property",method=["POST"],type="http",auth="none",csrf=False)
    def post_property(self):
        args = request.httprequest.data.decode()
        vals = json.loads(args)
        if not vals.get('name'):
            return request.make_json_response({
                "message":"name is required",
            },status=400)
        try:
            res = request.env['property'].sudo().create(vals)
            if res:
                return request.make_json_response({
                    "message":"Property created successfully",
                    "id":res.id,
                },status=201)
        except Exception as error:
            return request.make_json_response({
                "error": error
            }, status=400)

    @http.route("/v1/property/<int:property_id>", method=["PUT"], type="http", auth="none", csrf=False)
    def update_property(self,property_id):
        try:
            property_id = request.env['property'].sudo().search([("id","=",property_id)])
            print(property_id)
            args = request.httprequest.data.decode()
            vals = json.loads(args)
            print(vals)
            property_id.write(vals)
            print(property_id.garden_area)
            return request.make_json_response({
                "message": "Property has been updated successfully",
                "id": property_id,
                "name": property_id.name,
            }, status=201)
        except Exception as error:
            return request.make_json_response({
                "message": error
            }, status=400)

    @http.route("/v1/property/<int:property_id>", method=["GET"], type="http", auth="none", csrf=False)
    def get_property(self, property_id):
        try:
            property_id = request.env['property'].sudo().search([("id", "=", property_id)])
            if property_id:
                return request.make_json_response({
                    "message": "Property has been updated successfully",
                    "id": property_id,
                    "name": property_id.name,
                    "ref": property_id.ref,
                    "description": property_id.description,
                    "bedrooms": property_id.bedrooms,
                }, status=201)
            else:
                return request.make_json_response({
                    "message": "ID does not exist",
                }, status=400)
        except Exception as error:
            return request.make_json_response({
                "message": error
            }, status=400)

    @http.route("/v1/property/<int:property_id>", method=["DELETE"], type="http", auth="none", csrf=False)
    def delete_property(self, property_id):
        try:
            property_id = request.env['property'].sudo().search([("id", "=", property_id)])
            if not property_id:
                return request.make_json_response({
                    "error": "ID does not exist",
                }, status=400)
            property_id.unlink()
            return request.make_json_response({
                "message": "property deleted successfully",
            }, status=200)
        except Exception as error:
            return request.make_json_response({
                "message": error
            }, status=400)

    @http.route("/v1/properties", method=["GET"], type="http", auth="none", csrf=False)
    def get_property_list(self):
        try:
            params = parse_qs(request.httprequest.query_string.decode('utf-8'))
            property_domain = []
            if params.get('state'):
                property_domain=[('state', '=', params.get('state')[0])]
            property_ids = request.env['property'].sudo().search(property_domain)
            if not property_ids:
                return request.make_json_response({
                    "error": "ID does not exist",
                },status=400)
            return request.make_json_response([{
                "id": property_id.id,
                "name": property_id.name,
                "ref": property_id.ref,
                "description": property_id.description,
                "bedrooms": property_id.bedrooms,
                }for property_id in property_ids], status=201)

        except Exception as error:
            return request.make_json_response({
                "message": error
            }, status=400)



