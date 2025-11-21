# products/models.py
from mongoengine import Document, StringField, FloatField, IntField

class Product(Document):
    name = StringField(required=True, max_length=200)
    description = StringField()
    price = FloatField(required=True)
    stock = IntField(default=0)
