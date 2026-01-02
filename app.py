from flask import Flask, request, make_response, jsonify
from flask_migrate import Migrate
from flask_restful import Api, Resource

from models import db, Restaurant, Pizza, RestaurantPizza

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.json.compact = False

migrate = Migrate(app, db)
db.init_app(app)

api = Api(app)


@app.route('/')
def index():
    return '<h1>Pizza Restaurant API</h1>'



@app.route('/restaurants', methods=['GET'])
def get_restaurants():
    restaurants = Restaurant.query.all()
    restaurants_dict = [restaurant.to_dict(only=('id', 'name', 'address')) for restaurant in restaurants]
    return make_response(jsonify(restaurants_dict), 200)


@app.route('/restaurants/<int:id>', methods=['GET'])
def get_restaurant_by_id(id):
    restaurant = Restaurant.query.filter_by(id=id).first()
    
    if restaurant is None:
        return make_response(jsonify({"error": "Restaurant not found"}), 404)
    

    restaurant_dict = restaurant.to_dict(only=(
        'id', 
        'name', 
        'address', 
        'restaurant_pizzas.id',
        'restaurant_pizzas.price',
        'restaurant_pizzas.pizza_id',
        'restaurant_pizzas.restaurant_id',
        'restaurant_pizzas.pizza.id',
        'restaurant_pizzas.pizza.name',
        'restaurant_pizzas.pizza.ingredients'
    ))
    

    response = {
        "id": restaurant_dict['id'],
        "name": restaurant_dict['name'],
        "address": restaurant_dict['address'],
        "restaurant_pizzas": []
    }
    
    for rp in restaurant_dict.get('restaurant_pizzas', []):
        response['restaurant_pizzas'].append({
            "id": rp['id'],
            "pizza": {
                "id": rp['pizza']['id'],
                "name": rp['pizza']['name'],
                "ingredients": rp['pizza']['ingredients']
            },
            "pizza_id": rp['pizza_id'],
            "price": rp['price'],
            "restaurant_id": rp['restaurant_id']
        })
    
    return make_response(jsonify(response), 200)


@app.route('/restaurants/<int:id>', methods=['DELETE'])
def delete_restaurant(id):
    restaurant = Restaurant.query.filter_by(id=id).first()
    
    if restaurant is None:
        return make_response(jsonify({"error": "Restaurant not found"}), 404)
    
    db.session.delete(restaurant)
    db.session.commit()
    
    return make_response('', 204)


@app.route('/pizzas', methods=['GET'])
def get_pizzas():
    pizzas = Pizza.query.all()
    pizzas_dict = [pizza.to_dict(only=('id', 'name', 'ingredients')) for pizza in pizzas]
    return make_response(jsonify(pizzas_dict), 200)


@app.route('/restaurant_pizzas', methods=['POST'])
def create_restaurant_pizza():
    data = request.get_json()
    
    try:
        new_restaurant_pizza = RestaurantPizza(
            price=data.get('price'),
            pizza_id=data.get('pizza_id'),
            restaurant_id=data.get('restaurant_id')
        )
        
        db.session.add(new_restaurant_pizza)
        db.session.commit()
        
        response = new_restaurant_pizza.to_dict(only=(
            'id',
            'price',
            'pizza_id',
            'restaurant_id',
            'pizza.id',
            'pizza.name',
            'pizza.ingredients',
            'restaurant.id',
            'restaurant.name',
            'restaurant.address'
        ))
        
        formatted_response = {
            "id": response['id'],
            "pizza": {
                "id": response['pizza']['id'],
                "name": response['pizza']['name'],
                "ingredients": response['pizza']['ingredients']
            },
            "pizza_id": response['pizza_id'],
            "price": response['price'],
            "restaurant": {
                "id": response['restaurant']['id'],
                "name": response['restaurant']['name'],
                "address": response['restaurant']['address']
            },
            "restaurant_id": response['restaurant_id']
        }
        
        return make_response(jsonify(formatted_response), 201)
        
    except ValueError as e:
        return make_response(jsonify({"errors": ["validation errors"]}), 400)
    except Exception as e:
        db.session.rollback()
        return make_response(jsonify({"errors": ["validation errors"]}), 400)


if __name__ == '__main__':
    app.run(port=5555, debug=True)