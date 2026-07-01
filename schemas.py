# import base model
from pydantic import BaseModel

# registration schema
class RegisterSchema(BaseModel):

    # username
    username : str

    # password
    password:str

    # role
    role:str

    # patient name
    patient_name: str

    # age
    age : int

    # gender
    gender : str
    
    # blood group
    blood_group: str

    # mobile number
    mobile : str

    # email address
    email:str


# login schema
class LoginSchema(BaseModel):

    # username
    username:str

    # password
    password:str

# day_2 
# profile update schema
class UpdateProfileSchema(BaseModel):

    # patient name
    patient_name: str

     # age
    age : int

    # gender
    gender : str
    
    # blood group
    blood_group: str

    # mobile number
    mobile : str

    # email address
    email:str

