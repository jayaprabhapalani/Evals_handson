from langchain_core.tools import tool
from Data import get_user,get_user_purchases
from dotenv import load_dotenv
from objects import PurchaseItem,RefundAmount
from datetime import date, timedelta
import logging


load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s'
)

@tool
def get_user_purchase_history(user:str)->dict:
    """
    This tool takes the user's username and return a dict of the 
    purchase history if the user exists.
    """
    
    logging.info(f"Using get_user_purchase_history tool on user_id:{user}")
    
    if get_user(username=user):
        purchase=get_user_purchases(username=user)
        return purchase
    
    return {"status":"User not found"}   


@tool
def calculate_right_refund(user:str, items:list[PurchaseItem])->RefundAmount:
    """
    This tool takes a list of items to be returned and the username and will return the how much
    the refund is worth
    """
    
    logging.info(f"Using calculate_right_refund tool on user:{user}")
    
    if get_user(username=user):
        total_refund=0
        purchases=get_user_purchases(username=user)
        
        cutoff = date.today() - timedelta(days=30)
        for item in items:
            for purchase in purchases:
                if purchase["item_name"] == item.name:
                    purchase_date = date.fromisoformat(purchase["purchase_date"])
                    if purchase_date >= cutoff:
                        total_refund += purchase["price"]
        return RefundAmount(amount=round(total_refund, 2))

    return RefundAmount(amount=0)


@tool
def issue_refund_ticket(user:str,refund_amount:float)->str:
    """
    This tool will send a ticket to the right team to return the refund
    """
    logging.info(f"Using issue_refund_ticket tool on user:{user}")
    
    return f" A refund ticket has been issued successfully with the amount of {refund_amount}"
 

@tool
def get_today_date(user:str)->str:
    """
    This tool will return the current date
    """
    logging.info(f"Using get_today_date tool on user:{user}")
    
    return str(date.today())      
    

#print(get_user_purchase_history.invoke("user1003"))
#print(calculate_right_refund.invoke({"user": "user1003", "items": [PurchaseItem(name="ruler"), PurchaseItem(name="pencil_case")]}))
#print(get_user_purchase_history.invoke("user1003"))