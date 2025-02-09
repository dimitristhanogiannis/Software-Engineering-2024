# Import the SQLAlchemy instance
from app import db
from werkzeug.security import generate_password_hash, check_password_hash


# Users Table
class User(db.Model):
    __tablename__ = 'users'
    
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(255), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

    admin = db.relationship("Admin", back_populates="user", uselist=False)
    operator = db.relationship("Operator", back_populates="user", uselist=False)

    def __repr__(self):
        return f'<User {self.username}>'

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)
    

# Admin Table
class Admin(db.Model):
    __tablename__ = 'admin'
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), primary_key=True)

    user = db.relationship("User", back_populates="admin")

    def __repr__(self):
        return f'<Admin {self.user_id}>'

# Operator Table
class Operator(db.Model):
    __tablename__ = 'operator'
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), primary_key=True)
    operator_id = db.Column(db.String(4), unique=True, nullable=False)
    operator_name = db.Column(db.String(255), unique=True, nullable=True)
    operator_email = db.Column(db.String(100), nullable=False)

    user = db.relationship("User", back_populates="operator")
    tolls = db.relationship("TollBelongsToOperator", back_populates="operator")
    tags = db.relationship("TagHasOperator", back_populates="operator")

    def __repr__(self):
        return f'<Operator {self.operator_name}>'

# Toll Table
class Toll(db.Model):
    __tablename__ = 'toll'
    toll_id = db.Column(db.String(10), primary_key=True)
    toll_operator_id = db.Column(db.String(4), nullable=True)
    operator_name = db.Column(db.String(255), nullable=True)
    toll_name = db.Column(db.String(255), unique=True, nullable=True)
    PM = db.Column(db.String(4), nullable=True)
    locality = db.Column(db.String(255), nullable=True)
    road = db.Column(db.String(255), nullable=True)
    lat = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    toll_email = db.Column(db.String(255), nullable=False)
    Price1 = db.Column(db.Numeric(10, 2), nullable=False)
    Price2 = db.Column(db.Numeric(10, 2), nullable=False)
    Price3 = db.Column(db.Numeric(10, 2), nullable=False)
    Price4 = db.Column(db.Numeric(10, 2), nullable=False)

    passes = db.relationship("Pass", back_populates="toll")
    operators = db.relationship("TollBelongsToOperator", back_populates="toll")

    def __repr__(self):
        return f'<Toll {self.toll_name}>'

# Tag Table
class Tag(db.Model):
    __tablename__ = 'tag'
    tag_ref = db.Column(db.String(10), primary_key=True)
    balance = db.Column(db.Numeric(10, 2), nullable=True)
    tag_operator_id = db.Column(db.String(4), nullable=True)

    passes = db.relationship("Pass", back_populates="tag")
    operators = db.relationship("TagHasOperator", back_populates="tag")

    def __repr__(self):
        return f'<Tag {self.tag_ref}>'

# Pass Table
class Pass(db.Model):
    __tablename__ = 'pass'
    pass_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    timestmp = db.Column(db.DateTime, nullable=True)
    toll_id = db.Column(db.String(10), db.ForeignKey('toll.toll_id'), nullable=True)
    tag_ref = db.Column(db.String(10), db.ForeignKey('tag.tag_ref'), nullable=True)
    tag_operator_id = db.Column(db.String(4), nullable=True)
    charge = db.Column(db.Numeric(10, 2), nullable=True)

    toll = db.relationship("Toll", back_populates="passes")
    tag = db.relationship("Tag", back_populates="passes")

    def __repr__(self):
        return f'<Pass {self.pass_id}>'


# Operator Delinquency Table
class OperatorDelinquency(db.Model):
    __tablename__ = 'operator_delinquency'
    debtor_id = db.Column(db.String(4), db.ForeignKey('operator.operator_id'), primary_key=True)
    creditor_id = db.Column(db.String(4), db.ForeignKey('operator.operator_id'), primary_key=True)
    debt = db.Column(db.Numeric(10, 2), nullable=False)
    day = db.Column(db.DateTime, primary_key=True)

    # Add relationships to the Operator model
    debtor = db.relationship("Operator", foreign_keys=[debtor_id], 
                           backref=db.backref("debts", cascade="all, delete-orphan"))
    creditor = db.relationship("Operator", foreign_keys=[creditor_id], 
                             backref=db.backref("credits", cascade="all, delete-orphan"))

    def __repr__(self):
        return f'<OperatorDelinquency {self.debtor_id} -> {self.creditor_id}>'


# Tag-Operator Relationship Table
class TagHasOperator(db.Model):
    __tablename__ = 'tag_has_operator'
    user_id = db.Column(db.Integer, db.ForeignKey('operator.user_id'), primary_key=True)
    tag_ref = db.Column(db.String(10), db.ForeignKey('tag.tag_ref'), primary_key=True)

    operator = db.relationship("Operator", back_populates="tags")
    tag = db.relationship("Tag", back_populates="operators")

    def __repr__(self):
        return f'<TagHasOperator {self.user_id} -> {self.tag_ref}>'

# Toll-Operator Relationship Table
class TollBelongsToOperator(db.Model):
    __tablename__ = 'toll_belongsto_operator'
    toll_id = db.Column(db.String(10), db.ForeignKey('toll.toll_id'), primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('operator.user_id'), primary_key=True)

    toll = db.relationship("Toll", back_populates="operators")
    operator = db.relationship("Operator", back_populates="tolls")

    def __repr__(self):
        return f'<TollBelongsToOperator {self.toll_id} -> {self.user_id}>'