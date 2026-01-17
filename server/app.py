#!/usr/bin/env python3

from models import db, Sweet, Vendor, VendorSweet
from flask_migrate import Migrate
from flask import Flask, request, make_response
from flask_restful import Api, Resource
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.environ.get(
    "DB_URI", f"sqlite:///{os.path.join(BASE_DIR, 'app.db')}")

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.json.compact = False

migrate = Migrate(app, db)

db.init_app(app)

api = Api(app)

@app.route('/')
def home():
    return '<h1>Code challenge</h1>'


# GET /vendors - return list of all vendors
class Vendors(Resource):
    def get(self):
        vendors = Vendor.query.all()
        return [vendor.to_dict(only=('id', 'name')) for vendor in vendors], 200


# GET /vendors/:id - return vendor with vendor_sweets
class VendorByID(Resource):
    def get(self, id):
        vendor = Vendor.query.get(id)
        if not vendor:
            return {"error": "Vendor not found"}, 404
        return vendor.to_dict(rules=('-vendor_sweets.vendor',)), 200


# GET /sweets - return list of all sweets
class Sweets(Resource):
    def get(self):
        sweets = Sweet.query.all()
        return [sweet.to_dict(only=('id', 'name')) for sweet in sweets], 200


# GET /sweets/:id - return sweet by id
class SweetByID(Resource):
    def get(self, id):
        sweet = Sweet.query.get(id)
        if not sweet:
            return {"error": "Sweet not found"}, 404
        return sweet.to_dict(only=('id', 'name')), 200


# POST /vendor_sweets - create new vendor_sweet
class VendorSweets(Resource):
    def post(self):
        data = request.get_json()
        
        try:
            vendor_sweet = VendorSweet(
                price=data.get('price'),
                vendor_id=data.get('vendor_id'),
                sweet_id=data.get('sweet_id')
            )
            db.session.add(vendor_sweet)
            db.session.commit()
            
            return vendor_sweet.to_dict(rules=('-sweet.vendor_sweets', '-vendor.vendor_sweets')), 201
        except ValueError:
            db.session.rollback()
            return {"errors": ["validation errors"]}, 400
        except Exception as e:
            db.session.rollback()
            return {"errors": ["validation errors"]}, 400


# DELETE /vendor_sweets/:id - delete vendor_sweet
class VendorSweetByID(Resource):
    def delete(self, id):
        vendor_sweet = VendorSweet.query.get(id)
        if not vendor_sweet:
            return {"error": "VendorSweet not found"}, 404
        
        db.session.delete(vendor_sweet)
        db.session.commit()
        return {}, 204


# Add routes
api.add_resource(Vendors, '/vendors')
api.add_resource(VendorByID, '/vendors/<int:id>')
api.add_resource(Sweets, '/sweets')
api.add_resource(SweetByID, '/sweets/<int:id>')
api.add_resource(VendorSweets, '/vendor_sweets')
api.add_resource(VendorSweetByID, '/vendor_sweets/<int:id>')


if __name__ == '__main__':
    app.run(port=5555, debug=True)
