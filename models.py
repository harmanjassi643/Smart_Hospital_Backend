# import required SQLAlchemy columns
from sqlalchemy import Column, Integer, String

# import Base class
from database import Base

# create hospital_users tables
# create a class named patient that defines the structure of the hospital_users tables
class Patient(Base):

    # table name
    __tablename__ = "hospital_users"

    # primary key
    id = Column(Integer, primary_key = True , index = True)
    # index = True creates a database index that speeds up searching and retrieving records from the column

    # username
    username = Column(String, unique = True, nullable = False)

    # password
    password = Column(String, nullable= False)

    # role
    role = Column(String, nullable= False)

    # patient_name
    patient_name = Column(String, nullable= False)

    # patient age
    age = Column(Integer)

    # gender
    gender = Column(String)

    # blood group
    blood_group = Column(String)

    # mobile number
    mobile = Column(String)

    # email address
    email = Column(String)