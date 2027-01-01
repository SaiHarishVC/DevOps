from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello_world():
    return 'Hello, World!'

if __name__ == '__main__':
  app.run(debug=False, host='0.0.0.0', port=8000)



# curl -L http://10.244.0.24:8000