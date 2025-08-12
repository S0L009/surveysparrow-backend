from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class Feedback(BaseModel):   
    data : List[Dict[str, Any]]