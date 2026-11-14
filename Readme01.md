### Security

- As an administrator, I want to maintain an audit trail of important system activities.
- As an administrator, I want to back up the database regularly.

# Bikeuser

| Field                  | Purpose                |
| ---------------------- | ---------------------- |
| User ID                | Primary key            |
| First Name             | Customer's first name  |
| Last Name              | Customer's last name   |
| Username               | Login username         |
| Password               | Secure password        |
| Email                  | Contact email          |
| Phone Number           | Contact number         |
| Address                | Home address           |
| Date of Birth          | Verify age             |
| Driving Licence Number | Licence verification   |
| Licence Expiry Date    | Check licence validity |
| Role                   | Customer, Staff, Admin |
| Account Status         | Active, Suspended      |
| Date Registered        | Registration date      |

# Motorbikes

| Field               | Purpose                       |
| ------------------- | ----------------------------- |
| Bike ID             | Primary key                   |
| Registration Number | Vehicle registration          |
| Make                | Honda, Yamaha, BMW            |
| Model               | MT-07, CBR650R                |
| Year                | Manufacturing year            |
| Colour              | Bike colour                   |
| Engine Size         | e.g. 650cc                    |
| Fuel Type           | Petrol, Electric              |
| Transmission        | Manual, Automatic             |
| Daily Rental Price  | Hire cost                     |
| Availability        | Available/Unavailable         |
| Condition           | Excellent, Good, Needs Repair |
| Image               | Bike photo                    |

# Bookings

| Field             | Purpose                   |
| ----------------- | ------------------------- |
| Booking ID        | Primary key               |
| Booking Reference | Unique reference          |
| Customer ID       | Linked user               |
| Motorbike ID      | Linked bike               |
| Pickup Date       | Collection date           |
| Return Date       | Return date               |
| Pickup Time       | Collection time           |
| Pickup Location   | Collection point          |
| Return Location   | Drop-off point            |
| Booking Status    | Requested, Approved, etc. |
| Total Days        | Rental duration           |
| Total Price       | Rental cost               |
| Deposit           | Security deposit          |
| Notes             | Additional comments       |
| Booking Date      | Date created              |

# These tables are for future improvements

# Booking Progress

| Field        | Purpose         |
| ------------ | --------------- |
| Progress ID  | Primary key     |
| Booking ID   | Related booking |
| Status       | Current stage   |
| Updated By   | Staff member    |
| Date Updated | Timestamp       |
| Notes        | Staff comments  |

# Payment

| Field                 | Purpose                   |
| --------------------- | ------------------------- |
| Payment ID            | Primary key               |
| Booking ID            | Linked booking            |
| Amount                | Payment amount            |
| Deposit               | Deposit paid              |
| Payment Method        | Card, Cash, Bank Transfer |
| Payment Status        | Paid, Pending, Refunded   |
| Payment Date          | Date paid                 |
| Transaction Reference | Payment reference         |

# Maintenance

| Field          | Purpose           |
| -------------- | ----------------- |
| Maintenance ID | Primary key       |
| Bike ID        | Linked bike       |
| Service Type   | Oil change, Tyres |
| Date           | Service date      |
| Mileage        | Odometer          |
| Cost           | Service cost      |
| Garage         | Repair shop       |
| Notes          | Extra information |
