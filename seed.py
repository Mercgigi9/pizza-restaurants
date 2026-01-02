from app import app
from models import db, Restaurant, Pizza, RestaurantPizza
from random import randint, choice as rc

with app.app_context():
    
    print("Clearing database...")
    RestaurantPizza.query.delete()
    Restaurant.query.delete()
    Pizza.query.delete()
    
    print("Seeding restaurants...")
    restaurants = []
    restaurant_names = [
        "Karen's Pizza Shack",
        "Sanjay's Pizza",
        "Kiki's Pizza"
    ]
    
    addresses = [
        "address1",
        "address2",
        "address3"
    ]
    
    for i, name in enumerate(restaurant_names):
        restaurant = Restaurant(
            name=name,
            address=addresses[i]
        )
        restaurants.append(restaurant)
        db.session.add(restaurant)
    
    db.session.commit()
    
    print("Seeding pizzas...")
    pizzas = []
    pizza_data = [
        {"name": "Emma", "ingredients": "Dough, Tomato Sauce, Cheese"},
        {"name": "Geri", "ingredients": "Dough, Tomato Sauce, Cheese, Pepperoni"},
        {"name": "Melanie", "ingredients": "Dough, Sauce, Ricotta, Red peppers, Mustard"}
    ]
    
    for data in pizza_data:
        pizza = Pizza(
            name=data["name"],
            ingredients=data["ingredients"]
        )
        pizzas.append(pizza)
        db.session.add(pizza)
    
    db.session.commit()
    
    print("Seeding restaurant_pizzas...")
    restaurant_pizzas = []
    
    for restaurant in restaurants:
        for _ in range(randint(1, 3)):
            pizza = rc(pizzas)
            
            existing = RestaurantPizza.query.filter_by(
                restaurant_id=restaurant.id,
                pizza_id=pizza.id
            ).first()
            
            if not existing:
                rp = RestaurantPizza(
                    price=randint(1, 30),
                    restaurant_id=restaurant.id,
                    pizza_id=pizza.id
                )
                restaurant_pizzas.append(rp)
                db.session.add(rp)
    
    db.session.commit()
    
    print("Seeding complete!")