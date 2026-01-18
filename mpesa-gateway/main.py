import pyweber as pw
from components.home import Home

app = pw.Pyweber()

@app.route('/')
def home():
    return Home()

if __name__ == '__main__':
    app.run()