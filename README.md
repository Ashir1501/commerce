# Auctions: Real-time Commerce Bidding Application

## Setup
- python3 -m venv venv -> create virtual environment
- . venv/bin/activate -> activate virtual environment
- pip install -r requirements.txt -> installs all python dependencies
- python manage.py makemigrations
- python manage.py migrate
- python manage.py collectstatic

## Run the Application using
- uvicorn commerce.asgi:application --reload
  
## Basic Walkthrough
![register Image](https://github.com/Ashir1501/Images/blob/main/register1.png)
- Register users then login

![Create Listing](https://github.com/Ashir1501/Images/blob/main/create_listing.png)
- Create Listings/products

![home page](https://github.com/Ashir1501/Images/blob/main/cs50_commerce_index.png)
- Home Page

![listin/product detail page](https://github.com/Ashir1501/Images/blob/main/listing_detail_1.png)
- Listing/Product Detail page

![Place bids/comments](https://github.com/Ashir1501/Images/blob/main/bid_comments.png)
- Place Bid/comments on Listing Detail Page

## Python Libraries/Dependencies Explanation

### channels
- handles websockets, HTTP2 and background task in django application

### websockets
- protocol that enables two-way communication between client (browser) and server over a single long lived connection. this library is used by uvicorn to handle websocket connection request/ upgrade http request to websocket request since websocket connection is made from the browser. If need be install "uvicorn[standard]" which includes websocket and other production necessary libraries.
 
### uvicorn
- ASGI server implementation which handles multiple simultaneous connection

### whitenoise
- a middleware that allows serving static files efficiently from django application. mainly used in production. But since, using uvicorn to run the asgi application and it doesn't know how to serve staticfiles automatically so whitenoise is used to collect static file. if static_root not defined the collectstatic would store static file in default path.

## Some Important Files
### commerce/asgi.py
- Entry point for the application when using asgi server like uvicorn
### auctions/routing.py
- Maps websocket urls to specific consumers
- Similar to urls.py that maps to views.py
### auctions/consumers.py
- Handles websocket connection just like views thant handle http request.

## Demo Link
- [Click](https://www.youtube.com/watch?v=FbO7qMfkp7c&t=1s) to watch