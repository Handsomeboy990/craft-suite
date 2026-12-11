# Cancel a booking

Why this flow is drawn: it moves money back to a customer.

```mermaid
sequenceDiagram
%% source: src/modules/bookings, src/modules/payments
%% external: Customer, PaymentProvider
participant Customer
participant BookingService
participant RefundService
participant PaymentProvider
Customer->>BookingService: cancel(id)
alt more than 24 hours ahead
  BookingService->>RefundService: issue(bookingId)
  RefundService->>PaymentProvider: refund(amountMinor)
  PaymentProvider-->>RefundService: refunded
else less than 24 hours ahead
  BookingService-->>Customer: 409 LATE_CANCEL
end
```
