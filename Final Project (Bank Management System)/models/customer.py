class Customer:
    def __init__(self, customer_id, name, address, phone, id_name=None, id_value=None):
        # Validate customer_id
        if not isinstance(customer_id, int):
            raise ValueError("Customer ID must be an integer.")
        
        # Validate name
        if not name or not isinstance(name, str):
            raise ValueError("Name must be a non-empty string.")
        
        # Validate phone
        if not phone.isdigit() or len(phone) != 10:
            raise ValueError("Phone must be a 10-digit number.")
        
        # Validate government ID (optional for now)
        if id_name and not isinstance(id_name, str):
            raise ValueError("Gov ID Name must be a string.")
        if id_value and not isinstance(id_value, str):
            raise ValueError("Gov ID Value must be a string.")

        self.customer_id = customer_id
        self.name = name
        self.address = address
        self.phone = phone
        self.id_name = id_name
        self.id_value = id_value

    def __repr__(self):
        return (f"Customer({self.customer_id}, {self.name}, {self.address}, "
                f"{self.phone}, {self.id_name}, {self.id_value})")

