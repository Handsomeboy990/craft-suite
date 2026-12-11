# bookings

The surface and the core logic of the package. Private helpers and generated
code are left out.

```mermaid
classDiagram
%% source: src/modules/bookings
%% external: Injectable
class BookingService {
  +book(slotId) Booking
  +cancel(id) void
}
class BookingRepository {
  <<interface>>
  +insert(slotId) Booking
  +markCancelled(id) void
}
class Booking {
  +id string
  +status BookingStatus
}
BookingService --> BookingRepository
BookingService ..> Booking
Booking --> BookingStatus
```
