from flask_frozen import Freezer 
from myFlaskProject import app

app.config["FREEZER_DESTINATION"] = "docs"
app.config["FREEZER_RELATIVE_URLS"] = True 

Freezer(app).freeze()