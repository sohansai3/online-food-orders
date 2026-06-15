# Online Food Delivery System

## 📌 Overview

The Online Food Delivery System is a full-stack web application designed to simplify food ordering and delivery operations. The platform allows customers to browse restaurants, explore menus, place orders, track deliveries, and make secure online payments. Restaurant owners can manage menus, orders, and customer interactions, while administrators can oversee the entire platform through a centralized dashboard.

This project demonstrates modern web development, database management, and e-commerce concepts by providing a complete food ordering and delivery solution.

---

## 🚀 Features

### Customer Features

* User Registration and Login
* Browse Restaurants
* Search Food Items
* View Restaurant Menus
* Add Items to Cart
* Place Online Orders
* Secure Payment Gateway Integration
* Real-Time Order Tracking
* Order History Management
* Ratings and Reviews
* Favorite Restaurants and Dishes

### Restaurant Features

* Restaurant Registration
* Menu Management
* Add, Update, and Delete Food Items
* Order Management
* Sales Tracking
* Customer Feedback Monitoring

### Admin Features

* Admin Dashboard
* User Management
* Restaurant Management
* Order Monitoring
* Revenue Analytics
* Delivery Management
* System Reports and Statistics

---

## 🛠️ Technologies Used

### Frontend

* HTML5
* CSS3
* JavaScript
* Bootstrap
* React.js (Optional)

### Backend

* Python (Flask/Django)
* Node.js (Optional)

### Database

* MySQL
* SQLite
* PostgreSQL (Optional)

### Additional Tools

* REST APIs
* Payment Gateway APIs
* Google Maps API
* Chart.js

---

## 📂 Project Structure

```text
Online-Food-Delivery-System/
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── restaurants.html
│   ├── menu.html
│   ├── cart.html
│   ├── orders.html
│   └── admin/
│
├── database/
│   └── food_delivery.db
│
├── models/
│   ├── user.py
│   ├── restaurant.py
│   ├── menu.py
│   └── order.py
│
├── app.py
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### Clone the Repository

```bash
git clone https://github.com/your-username/Online-Food-Delivery-System.git
cd Online-Food-Delivery-System
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Linux/macOS

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## ▶️ Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

---

## 🧠 System Workflow

```text
User Registration/Login
          ↓
Browse Restaurants
          ↓
View Menu
          ↓
Add Items to Cart
          ↓
Place Order
          ↓
Payment Processing
          ↓
Order Confirmation
          ↓
Delivery Tracking
          ↓
Order Completion
```

---

## 🍔 Main Modules

### User Management

* User Registration
* Login Authentication
* Profile Management
* Order History

### Restaurant Management

* Restaurant Registration
* Menu Updates
* Food Item Management
* Sales Tracking

### Cart Management

* Add to Cart
* Remove Items
* Quantity Updates
* Price Calculation

### Order Management

* Order Placement
* Order Tracking
* Order Cancellation
* Delivery Status Updates

### Payment Management

* Online Payments
* Transaction Records
* Invoice Generation

### Analytics and Reports

* Sales Reports
* Customer Insights
* Revenue Analytics
* Popular Food Items

---

## 📊 Database Tables

### Users

| Field    | Type    |
| -------- | ------- |
| User_ID  | Integer |
| Name     | Varchar |
| Email    | Varchar |
| Password | Varchar |
| Phone    | Varchar |

### Restaurants

| Field         | Type    |
| ------------- | ------- |
| Restaurant_ID | Integer |
| Name          | Varchar |
| Address       | Varchar |
| Rating        | Float   |

### Menu

| Field         | Type    |
| ------------- | ------- |
| Item_ID       | Integer |
| Restaurant_ID | Integer |
| Item_Name     | Varchar |
| Price         | Decimal |

### Orders

| Field        | Type    |
| ------------ | ------- |
| Order_ID     | Integer |
| User_ID      | Integer |
| Total_Amount | Decimal |
| Status       | Varchar |

---

## 📈 Benefits

* Easy Food Ordering
* Improved Customer Experience
* Real-Time Order Tracking
* Efficient Restaurant Management
* Automated Billing
* Business Growth Through Analytics

---

## 🎯 Applications

* Food Delivery Startups
* Restaurants
* Cloud Kitchens
* Cafeterias
* University Food Services
* Corporate Food Ordering Systems

---

## 📊 Dashboard Features

* Order Analytics
* Revenue Reports
* Customer Statistics
* Restaurant Performance Tracking
* Delivery Monitoring
* Interactive Charts and Graphs

---

## 🔮 Future Enhancements

* AI-Based Food Recommendations
* Chatbot Ordering Assistant
* Multi-Vendor Support
* Real-Time Delivery Tracking with GPS
* Mobile Application Development
* Loyalty Rewards Program
* Voice-Based Food Ordering
* Subscription Meal Plans
* Dynamic Pricing System

---

## 🤝 Contributing

Contributions are welcome. Feel free to fork the repository, improve the project, and submit a pull request.

---

## 📜 License

This project is licensed under the MIT License.

---

## ⭐ Support

If you find this project useful, please give it a ⭐ on GitHub.

Your support helps improve the project and encourages future development.

---

## 🍕 Conclusion

The Online Food Delivery System provides a complete platform for customers, restaurants, and administrators to manage food ordering and delivery efficiently. By integrating modern web technologies, secure payment processing, and real-time order tracking, the system delivers a seamless and scalable food delivery experience.

**Built with ❤️ using Python, Web Development, Database Management, and E-Commerce Technologies.** 🍔🍕🚀
