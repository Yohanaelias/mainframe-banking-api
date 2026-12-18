import os 
import hmac
from flask import Flask, jsonify, request, render_template
import sqlite3
import subprocess
from decimal import Decimal, InvalidOperation

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/welcome',methods=['GET'])
def welcome():
    return jsonify({
     "message": "Welcome to Yohana Bank",
     "status": "success"
    })

@app.route('/api/customers/<int:customer_id>', methods=['GET'])   
def get_cutomer(customer_id):

    conn = sqlite3.connect('bank.db')
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM CUSTOMERS WHERE CUSTOMER_ID = ?",(customer_id,)
    ) 

    customer = cursor.fetchone()
    conn.close()

    if customer is None:
        return jsonify({"error": "Customer not found"}),404
    return jsonify(dict(customer))    


@app.route('/api/deposit/<int:customer_id>', methods=['POST'])
def make_deposit(customer_id):

    data = request.get_json(silent=True)

    try:
        amount = Decimal(str(data["amount"]))

        if not amount.is_finite():
            raise ValueError()

        if amount <= 0 or amount > Decimal("9999999.99"):
            raise ValueError()

        if amount != amount.quantize(Decimal("0.01")):
            raise ValueError()

    except (TypeError, KeyError, ValueError, InvalidOperation):
        return jsonify({"error": "Invalid deposit amount"}), 400

    conn = sqlite3.connect('bank.db')
    cursor = conn.cursor()

    try:
        conn.execute("Begin Immediate")  
        cursor.execute(
            "SELECT BALANCE FROM CUSTOMERS WHERE CUSTOMER_ID = ?",
             (customer_id,)
        )
        customer = cursor.fetchone()

        if customer is None:
            return jsonify({"error": "Customer not found"}), 404

        balance = Decimal(str(customer[0]))  

        result  = subprocess.run(
            ['./deposit'],
            input=f"{balance:.2f}\n{amount:.2f}\n",
            text=True,
            capture_output=True,
            timeout=5
        ) 

        if result.returncode == 8:
            return jsonify({"error": "Balance over flow"}), 400

        if result.returncode != 0:
            return jsonify({"error": "COBOL execution failed"}), 500

        new_balance = Decimal(result.stdout.strip())

        cursor.execute(
            "UPDATE CUSTOMERS SET BALANCE = ? WHERE CUSTOMER_ID = ?",
            (str(new_balance), customer_id)
        )

        conn.commit()

        return jsonify({
            "message": "Deposit Succesful",
            "customer_id": customer_id,
            "previous_balance": str(balance.quantize(Decimal("0.01"))),
            "deposit_amount": str(amount.quantize(Decimal("0.01"))),
            "new_balance": str(new_balance)
        }), 200

    except(sqlite3.Error, OSError, subprocess.TimeoutExpired, InvalidOperation) as error:
        print("Actual Error:", repr(error))
        return jsonify({"error": "Transcation failed"}),500

    finally:
        conn.close()              

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

@app.before_request
def protect_demo():
    password = os.environ.get("DEMO_PASSWORD")

    if not password:
        return

    auth = request.authorization

    if (
        auth
        and auth.type == "basic"
        and auth.username == "demo"
        and hmac.compare_digest(
            (auth.password or "").encode(),
            password.encode()
        )
    ):
        return

    return "Login required", 401, {
        "WWW-Authenticate": 'Basic realm="Yohana Bank"'
    }    
