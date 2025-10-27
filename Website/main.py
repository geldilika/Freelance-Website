from datetime import datetime, timedelta
from flask import Flask, render_template, session, url_for, redirect, flash, request
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from sqlalchemy import func
from wtforms import IntegerField, StringField, PasswordField, SubmitField, ValidationError, validators, FloatField, SelectField
import re
from flask_bcrypt import Bcrypt
from flask_login import current_user, login_user, login_required , logout_user, LoginManager, UserMixin
from flask_migrate import Migrate 
from wtforms.widgets import TextArea
import googlemaps
from werkzeug.security import generate_password_hash, check_password_hash
import warnings

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///login.db'
app.config['SECRET_KEY'] = 'LaSaporita'
app.config['GOOGLE_MAPS_API_KEY'] = 'AIzaSyBFLwwbcTfFg89tVC-rnyq3o4N8CI_5x_0'
db=SQLAlchemy(app)
bcrypt = Bcrypt(app)
migrate = Migrate(app, db)
app.app_context().push()

login_manager=LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return Users.query.get(int(user_id))

class Users(db.Model , UserMixin):
    id=db.Column(db.Integer, primary_key=True)
    username=db.Column(db.String(100), unique=True, nullable=False)
    Password=db.Column(db.String(100),nullable=False)
    review=db.relationship('chat', backref='user')
    basket_items = db.relationship('Basket', backref='user')
    liked_items = db.relationship('like', backref='user')
    orders = db.relationship('Order', backref='user')
    delivery_status = db.Column(db.Boolean, default=True)
    preparation_time = db.Column(db.Integer)
    status = db.Column(db.String(50))
    completed_orders = db.relationship('completed_order', backref='user')
    orderitem = db.relationship('OrderItem', backref='user')

class starter(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    item=db.Column(db.String(100), nullable=False)
    price=db.Column(db.Float,nullable=False)
    description=db.Column(db.Text)
    date_added = db.Column(db.DateTime, default=datetime.utcnow)
    baskets = db.relationship('Basket', backref='starter',)

class main(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    item=db.Column(db.String(100), nullable=False)
    price=db.Column(db.Float,nullable=False)
    description=db.Column(db.Text)
    date_added = db.Column(db.DateTime, default=datetime.utcnow)
    baskets = db.relationship('Basket', backref='main')

class side(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    item=db.Column(db.String(100), nullable=False)
    price=db.Column(db.Float,nullable=False)
    description=db.Column(db.Text)
    date_added = db.Column(db.DateTime, default=datetime.utcnow)
    baskets = db.relationship('Basket', backref='side')

class dessert(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    item=db.Column(db.String(100), nullable=False)
    price=db.Column(db.Float,nullable=False)
    description=db.Column(db.Text)
    date_added = db.Column(db.DateTime, default=datetime.utcnow)
    baskets = db.relationship('Basket', backref='dessert')

class drinks(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    item=db.Column(db.String(100), nullable=False)
    price=db.Column(db.Float,nullable=False)
    description=db.Column(db.Text)
    date_added = db.Column(db.DateTime, default=datetime.utcnow)
    baskets = db.relationship('Basket', backref='drinks')

class Basket(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    starter_id = db.Column(db.Integer, db.ForeignKey('starter.id'), nullable=True)
    main_id = db.Column(db.Integer, db.ForeignKey('main.id'), nullable=True)
    side_id = db.Column(db.Integer, db.ForeignKey('side.id'), nullable=True)
    dessert_id = db.Column(db.Integer, db.ForeignKey('dessert.id'), nullable=True)
    drinks_id = db.Column(db.Integer, db.ForeignKey('drinks.id'), nullable=True)
    quantity=db.Column(db.Integer, nullable=False, default=1)
    total_price=db.Column(db.Float, nullable=False)
    date_added=db.Column(db.DateTime, default=datetime.utcnow)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=True)
    completedOrder_id = db.Column(db.Integer, db.ForeignKey('completed_order.id'), nullable=True)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    items = db.relationship('OrderItem', backref='order')
    Address = db.Column(db.String(100), nullable=False)
    Postcode = db.Column(db.String(100), nullable=False)
    PhoneNumber=db.Column(db.Integer, nullable=False)
    min_delivery_time = db.Column(db.DateTime)
    max_delivery_time = db.Column(db.DateTime)
    status = db.Column(db.String(50), nullable=False, default='Preparing')
    Message = db.Column(db.Text)
    date_added = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'))
    item_type = db.Column(db.String(50), nullable=False)
    item_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    total_price = db.Column(db.Float, nullable=False)

class completed_order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    items = db.relationship('Basket', backref='completed_order')
    Address = db.Column(db.String(100), nullable=False)
    PhoneNumber=db.Column(db.Integer, nullable=False)
    min_delivery_time = db.Column(db.DateTime)
    max_delivery_time = db.Column(db.DateTime)
    status = db.Column(db.String(50), nullable=False)
    date_added = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

class chat(db.Model, UserMixin):
    id=db.Column(db.Integer, primary_key=True)
    Title=db.Column(db.String(100))
    Content=db.Column(db.Text)
    date_added=db.Column(db.DateTime, default=datetime.utcnow)
    users_id=db.Column(db.Integer, db.ForeignKey('users.id'))
    liked_items = db.relationship('like', backref='chat')

class like(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    chat_id = db.Column(db.Integer, db.ForeignKey('chat.id'), nullable=False)

class Menu(db.Model):
    id=db.Column(db.Integer,  primary_key=True)
    item=db.Column(db.String(100), nullable=False)
    price=db.Column(db.Float,nullable=False)
    category = db.Column(db.String(10), nullable=False)
    date_added = db.Column(db.DateTime, default=datetime.utcnow)

class Register(FlaskForm):
    username = StringField('username', validators=[validators.InputRequired()])
    password = PasswordField('password', validators=[validators.InputRequired()])
    ConfirmPassword = PasswordField( validators=[validators.InputRequired(), validators.EqualTo('password', message='Passwords must match')])
    sumbit = SubmitField('Register')

class Login(FlaskForm):
    username = StringField('username', validators=[validators.InputRequired()])
    password = PasswordField('password', validators=[validators.InputRequired()])
    sumbit = SubmitField('Login')
        
class Delivery(FlaskForm):
    open = SubmitField('Open Delivery')
    closed = SubmitField('Close Delivery')

class PreparationTime(FlaskForm):
    preparation_time = IntegerField('Preparation Time ', validators=[validators.InputRequired()])
    submit = SubmitField('Sumbit')

class Status(FlaskForm):
    status = SelectField('Status', choices=[('Preparing', 'Preparing'), ('Out for delivery', 'Out for delivery'), ('Arrived', 'Arrived')])
    orderid = IntegerField('Order ID', validators=[validators.InputRequired()])
    submit = SubmitField('Update Status')

class Address(FlaskForm):
    doorNumber = IntegerField('Door Number', validators=[validators.NumberRange(min=0, max=100000)])
    postcode = StringField('Postcode', validators=[validators.InputRequired()])
    PhoneNumber = IntegerField('Phone Number', validators=[validators.NumberRange(min=100000000, max=1000000000000)])
    Message = StringField('Message', widget=TextArea())
    submit = SubmitField('Submit')
        
class Food(FlaskForm):
    item = StringField('item', validators=[validators.InputRequired()])
    price = FloatField('price', validators=[validators.NumberRange(min=0, max=10000)])
    description = StringField('Description', validators=[validators.InputRequired()], widget=TextArea())
    category = SelectField('Category', choices=[('main', 'Main'), ('starter', 'Starter'),('dessert', 'Dessert'), ('side', 'Side'),('drinks','Drinks')], validators=[validators.InputRequired()])
    sumbit = SubmitField('sumbit')

class Reviews(FlaskForm):
    Title=StringField('Title', validators=[validators.InputRequired()])
    Content=StringField('Content', validators=[validators.InputRequired()], widget=TextArea())
    Sumbit=SubmitField('Sumbit')

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/menu')
def menu():
    Starters = starter.query.order_by(starter.date_added)
    Main = main.query.order_by(main.date_added)
    Side = side.query.order_by(side.date_added)
    Dessert = dessert.query.order_by(dessert.date_added)
    Drinks = drinks.query.order_by(drinks.date_added)
    return render_template('menu.html', Starters=Starters, Main=Main, Side=Side, Dessert=Dessert, Drinks=Drinks)

@app.route('/review')
def Home_Reviews():
    Chat = chat.query.order_by(chat.date_added)
    return render_template('Home_Reviews.html',Chat=Chat)

@app.route('/Home_Review/<int:id>')
def Home_Review(id):
    chats=chat.query.get_or_404(id)
    return render_template('Home_Review.html', chats=chats)

@app.route('/login', methods=['GET','POST'])
def login():
    form = Login()
    hashed_password = generate_password_hash('TollingtonLaSaporita174')
    if form.username.data=='La Saporita' and check_password_hash(hashed_password, form.password.data):
        return redirect(url_for('ownerChat'))
    elif form.validate_on_submit():
        users = Users.query.filter_by(username=form.username.data).first()
        if users and bcrypt.check_password_hash(users.Password,form.password.data):
            login_user(users)
            return redirect(url_for('customerHome'))
        else:
            flash ("login does not exist")
    return render_template('login.html', form=form, error=True)

@app.route('/register', methods=['GET','POST'])
def register():
    form = Register()
    if form.validate_on_submit():
        existing_user = Users.query.filter_by(username=form.username.data).first()
        if existing_user:
            flash('Username already exists.')
            return redirect(url_for('register'))
        else:
            password = form.password.data
            if len(password) < 6:
                flash('Password needs to be a minimum of 6 characters')
            elif re.search('[0-9]', password) is None:
                flash('Password must contain a number')
            elif re.search('[A-Z]', password) is None:
                flash('Password must have at least one uppercase letter')
            elif re.search('[a-z]', password) is None:
                flash('Password must have at least one lowercase letter')
            elif password != form.ConfirmPassword.data:
                flash('Passwords need to match')
            else:
                hashed = bcrypt.generate_password_hash(form.password.data)
                user = Users(username=form.username.data, Password=hashed)
                db.session.add(user)
                db.session.commit()
                return redirect(url_for('login'))
    return render_template('register.html', form=form, error=True)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/customerHome')
def customerHome():
    return render_template('customerHome.html')

@app.route('/customerMenu')
def customerMenu():
    Starters = starter.query.order_by(starter.date_added)
    Main = main.query.order_by(main.date_added)
    Side = side.query.order_by(side.date_added)
    Dessert = dessert.query.order_by(dessert.date_added)
    Drinks = drinks.query.order_by(drinks.date_added)
    return render_template('customerMenu.html', Starters=Starters, Main=Main, Side=Side, Dessert=Dessert, Drinks=Drinks)

@app.route('/customerChat', methods=['GET','POST'])
def customerChat():
    form = Reviews()
    if form.validate_on_submit():
        user = current_user.id
        Chat = chat(Title=form.Title.data , Content=form.Content.data, users_id=user)
        db.session.add(Chat)
        db.session.commit()
        flash('Review has been added')
    form.Title.data=''
    form.Content.data=''
    return render_template('customerChat.html',form=form)

@app.route('/customerChat/<int:id>')
def chats(id):
    chats=chat.query.get_or_404(id)
    return render_template('chats.html', chats=chats)

@app.route('/reviews/<int:id>')
def delete_chat(id):
    chat_delete = chat.query.get_or_404(id)
    if current_user.id == chat_delete.user.id:
        likes_delete = like.query.filter_by(chat_id=id).all()
        for like_delete in likes_delete:
            db.session.delete(like_delete)
        db.session.delete(chat_delete)
        db.session.commit()
        flash('Review has been deleted')
        return redirect(url_for('reviews'))
    else:
        flash('You are not authorised to delete this review')
        return redirect(url_for('reviews'))

@app.route('/Reviews')
def reviews():
    Chat = db.session.query(chat, func.count(like.id).label('like_count')) \
                      .outerjoin(like) \
                      .group_by(chat.id) \
                      .order_by(func.count(like.id).desc()) \
                      .all()
    liked = []
    for Like in current_user.liked_items:
        liked.append(Like.chat_id)
    return render_template('reviews.html', Chat=Chat,liked=liked)

@app.route('/like_review/<int:id>', methods=['POST','GET'])
def like_review(id):
    Like = like.query.filter_by(user_id=current_user.id, chat_id=id).first()
    if Like:
        db.session.delete(Like)
        db.session.commit()
        flash('This like has been removed')
        return redirect(url_for('reviews'))
    else:
        Like = like(user_id=current_user.id, chat_id=id)
        db.session.add(Like)
        db.session.commit()
        flash('You have liked the chat')
        return redirect(url_for('reviews'))

@app.route('/customerOrderHere', methods=['GET', 'POST'])
def customerOrderHere():
    delivery_status = Users.query.first().delivery_status
    if delivery_status:
        Starters = starter.query.order_by(starter.date_added)
        Main = main.query.order_by(main.date_added)
        Side = side.query.order_by(side.date_added)
        Dessert = dessert.query.order_by(dessert.date_added)
        Drinks = drinks.query.order_by(drinks.date_added)
        return render_template('customerOrderHere.html',Starters=Starters, Main=Main, Side=Side, Dessert=Dessert, Drinks=Drinks)
    else:
        return redirect(url_for('deliveryClosed'))

@app.route('/deliveryClosed')
def deliveryClosed():
    return render_template('deliveryClosed.html')

@app.route('/add_basket/<item_type>/<int:id>')
def add_basket(item_type, id):
    if item_type == 'starter':
        item = starter.query.get_or_404(id)
    if item_type == 'main':
        item = main.query.get_or_404(id)
    if item_type == 'side':
        item = side.query.get_or_404(id)
    if item_type == 'dessert':
        item = dessert.query.get_or_404(id)
    if item_type == 'drinks':
        item = drinks.query.get_or_404(id)
    basket_item = Basket.query.filter_by(user_id=current_user.id, starter_id=item.id if item_type == 'starter' else None, drinks_id=item.id if item_type == 'drinks' else None, main_id=item.id if item_type == 'main' else None, dessert_id=item.id if item_type == 'dessert' else None, side_id=item.id if item_type == 'side' else None).first()
    if basket_item:
        basket_item.quantity += 1
        flash('Item has been added to basket')  
    else:
        basket_item = Basket(user_id=current_user.id, starter_id=item.id if item_type == 'starter' else None, drinks_id=item.id if item_type == 'drinks' else None, main_id=item.id if item_type == 'main' else None, dessert_id=item.id if item_type == 'dessert' else None, side_id=item.id if item_type == 'side' else None, quantity=1, total_price=item.price)
        db.session.add(basket_item)
        flash('Item has been added to basket')
    db.session.commit()
    return redirect(url_for('customerOrderHere'))

@app.route('/delete_basket/<int:id>')
def delete_basket(id):
    basket_items = Basket.query.get_or_404(id)
    if basket_items:
        if basket_items.quantity <=1:
            db.session.delete(basket_items)
            flash('The item has been removed')
        else:
            basket_items.quantity -= 1
            price = basket_items.starter.price if basket_items.starter else basket_items.main.price if basket_items.main else basket_items.drinks.price if basket_items.drinks else basket_items.dessert.price if basket_items.dessert else basket_items.side.price 
            basket_items.total_price -= price
            flash('A quantity of the item has been removed')
    db.session.commit()
    return redirect(url_for('view_basket'))

@app.route('/add_quantity/<int:id>')
def add_quantity(id):
    basket_items = Basket.query.get_or_404(id)
    if basket_items:
        basket_items.quantity += 1
        price = basket_items.starter.price if basket_items.starter else basket_items.main.price if basket_items.main else basket_items.drinks.price if basket_items.drinks else basket_items.dessert.price if basket_items.dessert else basket_items.side.price 
        basket_items.total_price += price
        flash('item has been added')
    db.session.commit()
    return redirect(url_for('view_basket'))

@app.route('/basket')
def view_basket():
    basket_items = Basket.query.filter_by(user_id=current_user.id).all()
    for items in basket_items:
        price = items.starter.price if items.starter else items.main.price if items.main else items.drinks.price if items.drinks else items.dessert.price if items.dessert else items.side.price 
        items.total_price = items.quantity * price
    total_price = sum(item.total_price for item in basket_items)
    db.session.commit()
    return render_template('basket.html', basket_items=basket_items, total_price=total_price)

def calculate_duration(user_address, restaurant_address, gmaps_client):
    duration = gmaps_client.directions(user_address, restaurant_address, mode="driving")
    if duration:
        duration_sec = duration[0]['legs'][0]['duration']['value']
        duration_min = duration_sec / 60
        return duration_min

@app.route('/checkAddress',methods=['POST','GET'])
def checkAddress():
    form=Address()
    if form.validate_on_submit():
        user_address = form.postcode.data
        restaurant_address = 'N4 3AJ'
        gmaps = googlemaps.Client(key=app.config['GOOGLE_MAPS_API_KEY'])
        geocode = gmaps.geocode(user_address)
        if geocode:
            flash('Valid Postcode')
        else:
            flash('Invalid Postcode')
            return redirect(url_for('view_basket'))
        duration = calculate_duration(user_address, restaurant_address, gmaps)
        if duration>20:
            flash('Sorry your location is too far to order at La Saporita')
            return redirect(url_for('customerOrderHere'))
        else:
            basket_items = Basket.query.filter_by(user_id=current_user.id).all()
            user = Users.query.filter_by(id=current_user.id).first()
            preparation_time=user.preparation_time
            if preparation_time is not None:
                full_duration = duration + preparation_time
            else:
                full_duration = duration
            status = request.form.get('status')
            if status == 'Out for delivery':
                min_delivery_time = datetime.now() + timedelta(minutes=duration - 2) 
                max_delivery_time = datetime.now() + timedelta(minutes=duration + 8)
            else:
                min_delivery_time = datetime.now() + timedelta(minutes=full_duration - 2) 
                max_delivery_time = datetime.now() + timedelta(minutes=full_duration + 8)
            new_order = Order(user_id=current_user.id,Address=form.doorNumber.data, PhoneNumber=form.PhoneNumber.data, Postcode=user_address, Message=form.Message.data, min_delivery_time=min_delivery_time, max_delivery_time=max_delivery_time, status=status)
            db.session.add(new_order)
            db.session.commit()
            for basket_item in basket_items:
                if basket_item.user_id == current_user.id:
                    if basket_item.starter_id:
                        item_type = 'starter'
                        item_name = basket_item.starter.item
                    elif basket_item.main_id:
                        item_type = 'main'
                        item_name = basket_item.main.item
                    elif basket_item.side_id:
                        item_type = 'side'
                        item_name = basket_item.side.item
                    elif basket_item.dessert_id:
                        item_type = 'dessert'
                        item_name = basket_item.dessert.item
                    elif basket_item.drinks_id:
                        item_type = 'drinks'
                        item_name = basket_item.drinks.item
                    order_item = OrderItem(user_id=current_user.id, order_id=new_order.id, 
                    item_type=item_type,item_name=item_name,quantity=basket_item.quantity,total_price=basket_item.total_price)
                    db.session.add(order_item)
            Basket.query.filter_by(user_id=current_user.id, order_id=None).delete()
            db.session.commit()
            flash('Your location is close enough for delivery')
            return redirect(url_for('viewOrders'))
    return render_template('checkAddress.html',form=form)

@app.route('/viewOrders')
def viewOrders():
    orders = Order.query.filter_by(user_id=current_user.id).all()
    return render_template('viewOrder.html', orders=orders)

@app.route('/viewOrders/<int:id>')
def orders(id):
    orders=Order.query.get_or_404(id)
    return render_template('orders.html', orders=orders)

@app.route('/ownerMenu', methods=['GET','POST'])
def ownerMenu():
    form=Food()
    if form.validate_on_submit():
            if form.category.data == 'starter':
                Starter=starter(item=form.item.data,price=form.price.data,description=form.description.data)
                db.session.add(Starter)
            elif form.category.data == 'main':
                Main=main(item=form.item.data,price=form.price.data,description=form.description.data)
                db.session.add(Main)
            elif form.category.data == 'dessert':
                Dessert=dessert(item=form.item.data,price=form.price.data,description=form.description.data)
                db.session.add(Dessert)
            elif form.category.data == 'side':
                Side=side(item=form.item.data,price=form.price.data,description=form.description.data)
                db.session.add(Side)
            elif form.category.data == 'drinks':
                Drinks=drinks(item=form.item.data,price=form.price.data,description=form.description.data)
                db.session.add(Drinks)
            else:
                flash("Item cant be added")
            db.session.commit()
            form.item.data=''
            form.price.data=''
            form.category.data=''
            flash("Item added succesfully")
    Starters = starter.query.order_by(starter.date_added)
    Main = main.query.order_by(main.date_added)
    Side = side.query.order_by(side.date_added)
    Dessert = dessert.query.order_by(dessert.date_added)
    Drinks = drinks.query.order_by(drinks.date_added)
    return render_template('ownerMenu.html', form=form, Starters=Starters, Main=Main, Side=Side, Dessert=Dessert, Drinks=Drinks)

@app.route('/update_starter/<int:id>',methods=['POST','GET'])
def update_starter(id):
    form = Food()
    starter_update=starter.query.get_or_404(id)
    if request.method == 'POST':
        starter_update.item=form.item.data
        starter_update.price=form.price.data
        starter_update.description=form.description.data
        if starter_update:
            db.session.commit()
            flash('User updated')
            return render_template('update.html',form=form, starter_update=starter_update)
        else:
            flash('Error')
            return render_template('update.html',form=form, starter_update=starter_update)
    else:
        return render_template('update.html',form=form, starter_update=starter_update)

@app.route('/update_main/<int:id>',methods=['POST','GET'])
def update_main(id):
    form=Food()
    starter_update=main.query.get_or_404(id)
    if request.method == 'POST':
        starter_update.item=form.item.data
        starter_update.price=form.price.data
        starter_update.description=form.description.data
        if starter_update:
            db.session.commit()
            flash('User updated')
            return render_template('update.html',form=form, starter_update=starter_update)
        else:
            flash('Error')
            return render_template('update.html',form=form, starter_update=starter_update)
    else:
        return render_template('update.html',form=form, starter_update=starter_update)
    
@app.route('/update_side/<int:id>',methods=['POST','GET'])
def update_side(id):
    form=Food()
    starter_update=side.query.get_or_404(id)
    if request.method == 'POST':
        starter_update.item=form.item.data
        starter_update.price=form.price.data
        starter_update.description=form.description.data
        if starter_update:
            db.session.commit()
            flash('User updated')
            return render_template('update.html',form=form, starter_update=starter_update)
        else:
            flash('Error')
            return render_template('update.html',form=form, starter_update=starter_update)
    else:
        return render_template('update.html',form=form, starter_update=starter_update)
    
@app.route('/update_dessert/<int:id>',methods=['POST','GET'])
def update_dessert(id):
    form=Food()
    starter_update=dessert.query.get_or_404(id)
    if request.method == 'POST':
        starter_update.item=form.item.data
        starter_update.price=form.price.data
        starter_update.description=form.description.data
        if starter_update:
            db.session.commit()
            flash('User updated')
            return render_template('update.html',form=form, starter_update=starter_update)
        else:
            flash('Error')
            return render_template('update.html',form=form, starter_update=starter_update)
    else:
        return render_template('update.html',form=form, starter_update=starter_update)
    
@app.route('/update_drinks/<int:id>',methods=['POST','GET'])
def update_drinks(id):
    form=Food()
    starter_update=drinks.query.get_or_404(id)
    if request.method == 'POST':
        starter_update.item=form.item.data
        starter_update.price=form.price.data
        starter_update.description=form.description.data
        if starter_update:
            db.session.commit()
            flash('User updated')
            return render_template('update.html',form=form, starter_update=starter_update)
        else:
            flash('Error')
            return render_template('update.html',form=form, starter_update=starter_update)
    else:
        return render_template('update.html',form=form, starter_update=starter_update)
    
@app.route('/delete_starter/<int:id>',methods=['POST','GET'])
def delete_starter(id):
    form=Food()
    starter_delete=starter.query.get_or_404(id)
    if starter_delete:
        db.session.delete(starter_delete)
        db.session.commit()
        flash('You have been able to delete the item')
        Starters = starter.query.order_by(starter.date_added)
        Main = main.query.order_by(main.date_added)
        Side = side.query.order_by(side.date_added)
        Dessert = dessert.query.order_by(dessert.date_added)
        Drinks = drinks.query.order_by(drinks.date_added)
        return render_template('ownerMenu.html', Starters=Starters, Main=Main ,form=form,Side=Side,Dessert=Dessert,Drinks=Drinks)
    else:
        flash('Not able to delete')
        Starters = starter.query.order_by(starter.date_added)
        Main = main.query.order_by(main.date_added)
        Side = side.query.order_by(side.date_added)
        Dessert = dessert.query.order_by(dessert.date_added)
        Drinks = drinks.query.order_by(drinks.date_added)
        return render_template('ownerMenu.html', Starters=Starters, Main=Main ,form=form,Side=Side,Dessert=Dessert,Drinks=Drinks)

@app.route('/delete_main/<int:id>',methods=['POST','GET'])
def delete_main(id):
    form=Food()
    main_delete=main.query.get_or_404(id)
    if main_delete:
        db.session.delete(main_delete)
        db.session.commit()
        flash('You have been able to delete the item')
        Starters = starter.query.order_by(starter.date_added)
        Main = main.query.order_by(main.date_added)
        Side = side.query.order_by(side.date_added)
        Dessert = dessert.query.order_by(dessert.date_added)
        Drinks = drinks.query.order_by(drinks.date_added)
        return render_template('ownerMenu.html', Starters=Starters, Main=Main,form=form,Side=Side,Dessert=Dessert,Drinks=Drinks)
    else:
        flash('Not able to delete')
        Starters = starter.query.order_by(starter.date_added)
        Main = main.query.order_by(main.date_added)
        Side = side.query.order_by(side.date_added)
        Dessert = dessert.query.order_by(dessert.date_added)
        Drinks = drinks.query.order_by(drinks.date_added)
        return render_template('ownerMenu.html', Starters=Starters, Main=Main,form=form,Side=Side,Dessert=Dessert,Drinks=Drinks)

@app.route('/delete_side/<int:id>',methods=['POST','GET'])
def delete_side(id):
    form=Food()
    side_delete=side.query.get_or_404(id)
    if side_delete:
        db.session.delete(side_delete)
        db.session.commit()
        flash('You have been able to delete the item')
        Starters = starter.query.order_by(starter.date_added)
        Main = main.query.order_by(main.date_added)
        Side = side.query.order_by(side.date_added)
        Dessert = dessert.query.order_by(dessert.date_added)
        Drinks = drinks.query.order_by(drinks.date_added)
        return render_template('ownerMenu.html', Starters=Starters, Main=Main,form=form,Side=Side,Dessert=Dessert,Drinks=Drinks)
    else:
        flash('Not able to delete')
        Starters = starter.query.order_by(starter.date_added)
        Main = main.query.order_by(main.date_added)
        Side = side.query.order_by(side.date_added)
        Dessert = dessert.query.order_by(dessert.date_added)
        Drinks = drinks.query.order_by(drinks.date_added)
        return render_template('ownerMenu.html', Starters=Starters, Main=Main,form=form,Side=Side,Dessert=Dessert,Drinks=Drinks)

@app.route('/delete_dessert/<int:id>',methods=['POST','GET'])
def delete_dessert(id):
    form=Food()
    dessert_delete=dessert.query.get_or_404(id)
    if dessert_delete:
        db.session.delete(dessert_delete)
        db.session.commit()
        flash('You have been able to delete the item')
        Starters = starter.query.order_by(starter.date_added)
        Main = main.query.order_by(main.date_added)
        Side = side.query.order_by(side.date_added)
        Dessert = dessert.query.order_by(dessert.date_added)
        Drinks = drinks.query.order_by(drinks.date_added)
        return render_template('ownerMenu.html', Starters=Starters, Main=Main,form=form,Side=Side,Dessert=Dessert,Drinks=Drinks)
    else:
        flash('Not able to delete')
        Starters = starter.query.order_by(starter.date_added)
        Main = main.query.order_by(main.date_added)
        Side = side.query.order_by(side.date_added)
        Dessert = dessert.query.order_by(dessert.date_added)
        Drinks = drinks.query.order_by(drinks.date_added)
        return render_template('ownerMenu.html', Starters=Starters, Main=Main,form=form,Side=Side,Dessert=Dessert,Drinks=Drinks)

@app.route('/delete_drink/<int:id>',methods=['POST','GET'])
def delete_drink(id):
    form=Food()
    drink_delete=drinks.query.get_or_404(id)
    if drink_delete:
        db.session.delete(drink_delete)
        db.session.commit()
        flash('You have been able to delete the item')
        Starters = starter.query.order_by(starter.date_added)
        Main = main.query.order_by(main.date_added)
        Side = side.query.order_by(side.date_added)
        Dessert = dessert.query.order_by(dessert.date_added)
        Drinks = drinks.query.order_by(drinks.date_added)
        return render_template('ownerMenu.html', Starters=Starters, Main=Main,form=form,Side=Side,Dessert=Dessert,Drinks=Drinks)
    else:
        flash('Not able to delete')
        Starters = starter.query.order_by(starter.date_added)
        Main = main.query.order_by(main.date_added)
        Side = side.query.order_by(side.date_added)
        Dessert = dessert.query.order_by(dessert.date_added)
        Drinks = drinks.query.order_by(drinks.date_added)
        return render_template('ownerMenu.html', Starters=Starters, Main=Main,form=form,Side=Side,Dessert=Dessert,Drinks=Drinks)

@app.route('/printMenu')
def printMenu():
    Starters = starter.query.order_by(starter.date_added)
    Main = main.query.order_by(main.date_added)
    Side = side.query.order_by(side.date_added)
    Dessert = dessert.query.order_by(dessert.date_added)
    Drinks = drinks.query.order_by(drinks.date_added)
    return render_template('printMenu.html', Starters=Starters, Main=Main,Side=Side,Dessert=Dessert,Drinks=Drinks)

@app.route('/ownerChat')
def ownerChat():
    Chat = chat.query.order_by(chat.date_added)
    return render_template('ownerChat.html',Chat=Chat)

@app.route('/ownerChat/<int:id>')
def ownerChats(id):
    chats=chat.query.get_or_404(id)
    return render_template('ownerChats.html', chats=chats)

@app.route('/ownerDelivery', methods=['GET', 'POST'])
def ownerDelivery():
    orders = Order.query.all()
    form = Delivery()
    pform = PreparationTime()
    sforms = Status()
    users = Users.query.all()
    if sforms.validate_on_submit():
        order_id = sforms.orderid.data
        new_status = sforms.status.data
        order = Order.query.get(order_id)
        if order:
            order.status = new_status
            duration = calculate_duration(order.Postcode, 'N4 3AJ', googlemaps.Client(key=app.config['GOOGLE_MAPS_API_KEY']))
            if new_status == 'Out for delivery':
                order.min_delivery_time = datetime.now() + timedelta(minutes=duration - 5) 
                order.max_delivery_time = datetime.now() + timedelta(minutes=duration + 5)
            elif new_status == 'Preparing':
                user = Users.query.filter_by(id=order.user_id).first()
                preparation_time = user.preparation_time
                if preparation_time is not None:
                    full_duration = duration + preparation_time
                else: 
                    full_duration = duration
                order.min_delivery_time = datetime.now() + timedelta(minutes=full_duration - 5) 
                order.max_delivery_time = datetime.now() + timedelta(minutes=full_duration + 5)
            else:
                order.min_delivery_time = datetime.now() 
                order.max_delivery_time = datetime.now() 
            db.session.commit()
            flash(f'Order status updated successfully to {new_status}.')
        else:
            flash(f'Order with ID {order_id} not found.')
    if pform.validate_on_submit():
        preparation_time = pform.preparation_time.data
        for order in orders:
            user = Users.query.filter_by(id=order.user_id)
            user.preparation_time = preparation_time
        db.session.commit()
        flash(f'Preparation time set to {preparation_time} minutes.')
    if form.validate_on_submit():
        if form.open.data:
            for user in users:
                user.delivery_status = True
            db.session.commit()
            flash('Delivery is now open')
        elif form.closed.data:
            for user in users:
                user.delivery_status = False
            db.session.commit()
            flash('Delivery is now closed')
    return render_template('ownerDelivery.html',orders=orders, form=form, pform=pform, sforms=sforms)

@app.route('/complete_order/<int:id>')
def complete_order(id):
    orders=Order.query.get_or_404(id)
    db.session.delete(orders)
    complete_order=completed_order(user_id=orders.user_id,Address=orders.Address,PhoneNumber=orders.PhoneNumber,min_delivery_time=orders.min_delivery_time,max_delivery_time=orders.max_delivery_time,status=orders.status,date_added=orders.date_added)
    db.session.add(complete_order)
    db.session.commit()
    flash('Order has been completed')
    return redirect(url_for('ownerDelivery'))

@app.route('/completedOrders', methods=['GET'])
def completedOrders():
    completed_orders = completed_order.query.filter_by(user_id=current_user.id).all()
    return render_template('completed_orders.html', completed_orders=completed_orders)

if __name__ == "__main__":
    app.run(debug=True)
