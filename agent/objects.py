from pydantic import BaseModel , Field


class Answer(BaseModel):
    """Answer object to store the answer returned by the agent."""

    answer: str = Field(description="the answer from the agent for the user's query")
    conversation:bool = Field(description="whether the agent should continue the conversation or not."\
                "If the agent made decision about the refund then it should be stop"\
                "if it need more info then it is True",default_factory=True)
    

class PurchaseItem(BaseModel):
    name:str =Field(description="name of the item purchased")
    
class RefundAmount(BaseModel):
    amount:float =Field(description="the amount to be refunded")    

    
