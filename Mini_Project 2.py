import mysql.connector
import pandas as pd
import numpy as np


conn = mysql.connector.connect(
    host="localhost",
    port=3306,
    user="root",
    password="233n1a05d8",
    database="inventory_db"
)

cursor = conn.cursor()


def load_products():
    return pd.read_sql("SELECT * FROM products", conn)


def load_sales():
    return pd.read_sql("""
        SELECT 
            s.Sale_ID,
            s.Product_ID,
            p.Product_Name,
            p.Category,
            s.Quantity,
            s.Sale_Amount,
            s.Sale_Date
        FROM sales s
        JOIN products p
        ON s.Product_ID = p.Product_ID
    """, conn)


def view_products():
    df = load_products()

    if df.empty:
        print("No products available.")
    else:
        print("\n========== PRODUCTS ==========")
        print(df.to_string(index=False))


def add_product():

    try:
        product_id = int(input("Enter Product ID: "))

        df = load_products()

        if product_id in df["Product_ID"].values:
            print("Product ID already exists.")
            return

        name = input("Enter Product Name: ")
        category = input("Enter Category: ")
        price = float(input("Enter Price: "))
        stock = int(input("Enter Stock Quantity: "))

        if price < 0 or stock < 0:
            print("Price and stock cannot be negative.")
            return

        cursor.execute("""
            INSERT INTO products
            (Product_ID, Product_Name, Category, Price, Stock)
            VALUES (%s, %s, %s, %s, %s)
        """, (product_id, name, category, price, stock))

        conn.commit()

        print("Product added successfully.")

    except ValueError:
        print("Enter valid values.")


def update_product():

    try:
        product_id = int(input("Enter Product ID: "))

        df = load_products()

        if product_id not in df["Product_ID"].values:
            print("Product does not exist.")
            return

        print("\n1. Product Name")
        print("2. Category")
        print("3. Price")
        print("4. Stock")

        option = int(input("Enter option: "))

        if option == 1:
            name = input("Enter new product name: ")

            cursor.execute("""
                UPDATE products
                SET Product_Name=%s
                WHERE Product_ID=%s
            """, (name, product_id))

        elif option == 2:
            category = input("Enter new category: ")

            cursor.execute("""
                UPDATE products
                SET Category=%s
                WHERE Product_ID=%s
            """, (category, product_id))

        elif option == 3:
            price = float(input("Enter new price: "))

            cursor.execute("""
                UPDATE products
                SET Price=%s
                WHERE Product_ID=%s
            """, (price, product_id))

        elif option == 4:
            stock = int(input("Enter new stock: "))

            cursor.execute("""
                UPDATE products
                SET Stock=%s
                WHERE Product_ID=%s
            """, (stock, product_id))

        else:
            print("Invalid option.")
            return

        conn.commit()

        print("Product updated successfully.")

    except ValueError:
        print("Enter valid values.")


def delete_product():

    try:
        product_id = int(input("Enter Product ID: "))

        df = load_products()

        if product_id not in df["Product_ID"].values:
            print("Product does not exist.")
            return

        cursor.execute("""
            DELETE FROM products
            WHERE Product_ID=%s
        """, (product_id,))

        conn.commit()

        print("Product deleted successfully.")

    except ValueError:
        print("Enter a valid Product ID.")

    except mysql.connector.Error:
        print("Cannot delete product because it has sales records.")


def search_product():

    try:
        product_id = int(input("Enter Product ID: "))

        df = load_products()

        result = df[df["Product_ID"] == product_id]

        if result.empty:
            print("Product not found.")
        else:
            print(result.to_string(index=False))

    except ValueError:
        print("Enter a valid Product ID.")



def record_sale():

    try:
        product_id = int(input("Enter Product ID: "))
        quantity = int(input("Enter quantity sold: "))

        if quantity <= 0:
            print("Quantity must be greater than zero.")
            return

        df = load_products()

        product = df[df["Product_ID"] == product_id]

        if product.empty:
            print("Product not found.")
            return

        stock = int(product.iloc[0]["Stock"])
        price = float(product.iloc[0]["Price"])

        if quantity > stock:
            print("Insufficient stock.")
            return

        sale_amount = quantity * price

        cursor.execute("""
            INSERT INTO sales
            (Product_ID, Quantity, Sale_Amount, Sale_Date)
            VALUES (%s, %s, %s, CURDATE())
        """, (product_id, quantity, sale_amount))

        cursor.execute("""
            UPDATE products
            SET Stock = Stock - %s
            WHERE Product_ID = %s
        """, (quantity, product_id))

        conn.commit()

        print("Sale recorded successfully.")
        print("Sale Amount:", sale_amount)

    except ValueError:
        print("Enter valid values.")


def view_sales():

    df = load_sales()

    if df.empty:
        print("No sales records available.")
    else:
        print("\n========== SALES ==========")
        print(df.to_string(index=False))


def sales_analysis():

    df = load_sales()

    if df.empty:
        print("No sales data available.")
        return

    total_revenue = np.sum(df["Sale_Amount"])
    total_quantity = np.sum(df["Quantity"])
    average_sale = np.mean(df["Sale_Amount"])

    print("\n========== SALES ANALYSIS ==========")

    print("Total Revenue:", total_revenue)
    print("Total Items Sold:", total_quantity)
    print("Average Sale Amount:", round(average_sale, 2))


def best_selling_product():

    df = load_sales()

    if df.empty:
        print("No sales data available.")
        return

    result = (
        df.groupby("Product_Name")["Quantity"]
        .sum()
        .sort_values(ascending=False)
    )

    print("\n========== BEST SELLING PRODUCTS ==========")
    print(result)

    print("\nBest Selling Product:")
    print(result.idxmax())

    print("Quantity Sold:", result.max())


def low_stock():

    df = load_products()

    result = df[df["Stock"] < 10]

    print("\n========== LOW STOCK PRODUCTS ==========")

    if result.empty:
        print("No low-stock products.")
    else:
        print(result.to_string(index=False))



def category_analysis():

    df = load_products()

    if df.empty:
        print("No products available.")
        return

    result = (
        df.groupby("Category")
        .agg(
            Products=("Product_ID", "count"),
            Total_Stock=("Stock", "sum")
        )
    )

    print("\n========== CATEGORY ANALYSIS ==========")
    print(result)


def sort_products():

    df = load_products()

    print("\n1. Sort by Product Name")
    print("2. Sort by Price")
    print("3. Sort by Stock")

    try:
        option = int(input("Enter option: "))

        if option == 1:
            print(df.sort_values("Product_Name").to_string(index=False))

        elif option == 2:
            print(df.sort_values("Price").to_string(index=False))

        elif option == 3:
            print(df.sort_values("Stock").to_string(index=False))

        else:
            print("Invalid option.")

    except ValueError:
        print("Enter a valid option.")



def export_excel():

    products = load_products()
    sales = load_sales()

    with pd.ExcelWriter("Inventory_Sales_Report.xlsx",
                        engine="openpyxl") as writer:

        products.to_excel(
            writer,
            sheet_name="Products",
            index=False
        )

        sales.to_excel(
            writer,
            sheet_name="Sales",
            index=False
        )

    print("Report exported successfully.")
    print("File: Inventory_Sales_Report.xlsx")



choice = 0

while choice != 14:

    print("\n======================================")
    print("   INVENTORY & SALES MANAGEMENT")
    print("======================================")

    print("1. View Products")
    print("2. Add Product")
    print("3. Update Product")
    print("4. Delete Product")
    print("5. Search Product")
    print("6. Record Sale")
    print("7. View Sales")
    print("8. Sales Analysis")
    print("9. Best Selling Product")
    print("10. Low Stock Products")
    print("11. Category Analysis")
    print("12. Sort Products")
    print("13. Export Report to Excel")
    print("14. Exit")

    try:
        choice = int(input("\nEnter your choice: "))

        if choice == 1:
            view_products()

        elif choice == 2:
            add_product()

        elif choice == 3:
            update_product()

        elif choice == 4:
            delete_product()

        elif choice == 5:
            search_product()

        elif choice == 6:
            record_sale()

        elif choice == 7:
            view_sales()

        elif choice == 8:
            sales_analysis()

        elif choice == 9:
            best_selling_product()

        elif choice == 10:
            low_stock()

        elif choice == 11:
            category_analysis()

        elif choice == 12:
            sort_products()

        elif choice == 13:
            export_excel()

        elif choice == 14:
        
            print("Thank you for using the system.")

        else:
            print("Invalid choice.")

    except ValueError:
        print("Please enter a valid number.")


cursor.close()
conn.close()