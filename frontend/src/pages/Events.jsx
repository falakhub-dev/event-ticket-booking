
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  getEvents,
  bookEvent,
  searchEvents,
} from '../services/eventService';
import { useAuth } from '../context/AuthContext';

function Events() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const [bookingEvent, setBookingEvent] = useState(null);
  const [ticketCount, setTicketCount] = useState(1);
  const [bookingLoading, setBookingLoading] = useState(false);

  const [filters, setFilters] = useState({
    name: '',
    venue: '',
    category: '',
    min_price: '',
    max_price: '',
  });

  const { logout } = useAuth();

  const fetchEvents = async () => {
    try {
      setLoading(true);
      setError('');
      const data = await getEvents();
      setEvents(data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Unable to load events.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchEvents();
  }, []);

  const formatDate = (date) =>
    new Date(date).toLocaleString('en-IN', {
      dateStyle: 'medium',
      timeStyle: 'short',
    });

  const handleSearch = async (e) => {
    e.preventDefault();

    try {
      setLoading(true);
      setError('');

      const activeFilters = Object.fromEntries(
        Object.entries(filters).filter(([, value]) => value !== '')
      );

      const data = Object.keys(activeFilters).length
        ? await searchEvents(activeFilters)
        : await getEvents();

      setEvents(data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Search failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setFilters({
      name: '',
      venue: '',
      category: '',
      min_price: '',
      max_price: '',
    });
    fetchEvents();
  };

  const handleBooking = async () => {
    if (!bookingEvent || ticketCount < 1) return;

    try {
      setBookingLoading(true);
      setError('');
      setMessage('');

      await bookEvent(bookingEvent.id, Number(ticketCount));

      setMessage(
        `Successfully booked ${ticketCount} ticket(s) for ${bookingEvent.name}!`
      );

      setBookingEvent(null);
      setTicketCount(1);
      await fetchEvents();
    } catch (err) {
      setError(
        err.response?.data?.detail || 'Booking failed. Please try again.'
      );
    } finally {
      setBookingLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-100">
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-6 py-5 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-blue-700">
            EventEase
          </h1>

          <div className="flex gap-4 items-center">
            <span className="text-slate-600 hidden sm:block">
              Upcoming Events
            </span>

            <Link
              to="/my-bookings"
              className="text-blue-700 font-medium hover:underline"
            >
              My Bookings
            </Link>

            <button
              onClick={logout}
              className="bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded-lg"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-10">
        <div className="mb-8">
          <h2 className="text-3xl font-bold text-slate-800">
            Discover Events
          </h2>
          <p className="text-slate-500 mt-2">
            Find and book your favourite upcoming events.
          </p>
        </div>

        <form
          onSubmit={handleSearch}
          className="bg-white p-6 rounded-2xl shadow-sm mb-8"
        >
          <h3 className="text-lg font-semibold mb-4">
            Search Events
          </h3>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            <input
              type="text"
              placeholder="Search event name"
              value={filters.name}
              onChange={(e) =>
                setFilters({ ...filters, name: e.target.value })
              }
              className="border rounded-lg p-3 w-full"
            />

            <input
              type="text"
              placeholder="Search venue"
              value={filters.venue}
              onChange={(e) =>
                setFilters({ ...filters, venue: e.target.value })
              }
              className="border rounded-lg p-3 w-full"
            />

            <select
              value={filters.category}
              onChange={(e) =>
                setFilters({ ...filters, category: e.target.value })
              }
              className="border rounded-lg p-3 w-full"
            >
              <option value="">All Categories</option>
              <option value="concert">Concert</option>
              <option value="conference">Conference</option>
              <option value="sports">Sports</option>
              <option value="theatre">Theatre</option>
            </select>

            <input
              type="number"
              min="0"
              placeholder="Minimum price"
              value={filters.min_price}
              onChange={(e) =>
                setFilters({ ...filters, min_price: e.target.value })
              }
              className="border rounded-lg p-3 w-full"
            />

            <input
              type="number"
              min="0"
              placeholder="Maximum price"
              value={filters.max_price}
              onChange={(e) =>
                setFilters({ ...filters, max_price: e.target.value })
              }
              className="border rounded-lg p-3 w-full"
            />
          </div>

          <div className="flex gap-3 mt-4">
            <button
              type="submit"
              className="bg-blue-600 hover:bg-blue-700 text-white px-5 py-2 rounded-lg"
            >
              Search
            </button>

            <button
              type="button"
              onClick={handleReset}
              className="bg-slate-200 hover:bg-slate-300 px-5 py-2 rounded-lg"
            >
              Reset
            </button>
          </div>
        </form>

        {message && (
          <div className="bg-green-100 text-green-700 p-4 rounded-lg mb-6">
            {message}
          </div>
        )}

        {error && (
          <div className="bg-red-100 text-red-700 p-4 rounded-lg mb-6">
            {error}
          </div>
        )}

        {loading && (
          <p className="text-center py-10 text-slate-600">
            Loading events...
          </p>
        )}

        {!loading && !error && events.length === 0 && (
          <div className="bg-white rounded-xl p-10 text-center shadow-sm">
            <h3 className="text-xl font-semibold text-slate-700">
              No upcoming events
            </h3>
            <p className="text-slate-500 mt-2">
              Please check back later for new events.
            </p>
          </div>
        )}

        {!loading && events.length > 0 && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {events.map((event) => {
              const isPast = new Date(event.date_time) <= new Date();
              const isSoldOut = event.seats_available <= 0;

              return (
                <div
                  key={event.id}
                  className="bg-white rounded-2xl shadow-sm hover:shadow-lg transition p-6"
                >
                  <div className="flex justify-between items-center mb-4">
                    <span className="bg-blue-100 text-blue-700 text-xs font-semibold uppercase px-3 py-1 rounded-full">
                      {event.category}
                    </span>
                    <span className="text-sm text-slate-500">
                      {event.event_code}
                    </span>
                  </div>

                  <h3 className="text-xl font-bold text-slate-800">
                    {event.name}
                  </h3>

                  <p className="text-slate-500 mt-2">
                    📍 {event.venue}
                  </p>

                  <p className="text-slate-500 mt-2">
                    📅 {formatDate(event.date_time)}
                  </p>

                  <div className="border-t mt-5 pt-5 flex justify-between items-center">
                    <div>
                      <p className="text-xs text-slate-500">
                        Ticket Price
                      </p>
                      <p className="text-xl font-bold text-blue-700">
                        ₹{event.ticket_price}
                      </p>
                    </div>

                    <div className="text-right">
                      <p className="text-xs text-slate-500">
                        Available Seats
                      </p>
                      <p className="font-semibold text-slate-800">
                        {event.seats_available}
                      </p>
                    </div>
                  </div>

                  <button
                    disabled={isPast || isSoldOut}
                    onClick={() => {
                      setBookingEvent(event);
                      setTicketCount(1);
                      setError('');
                      setMessage('');
                    }}
                    className="w-full mt-5 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 disabled:cursor-not-allowed text-white py-3 rounded-lg font-semibold"
                  >
                    {isPast
                      ? 'Event Ended'
                      : isSoldOut
                        ? 'Sold Out'
                        : 'Book Tickets'}
                  </button>
                </div>
              );
            })}
          </div>
        )}
      </main>

      {bookingEvent && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-2xl p-6 w-full max-w-md shadow-xl">
            <div className="flex justify-between items-center mb-5">
              <h3 className="text-xl font-bold text-slate-800">
                Book Tickets
              </h3>
              <button
                onClick={() => setBookingEvent(null)}
                className="text-slate-500 hover:text-red-500 text-2xl"
              >
                ×
              </button>
            </div>

            <h4 className="font-semibold text-lg">
              {bookingEvent.name}
            </h4>

            <p className="text-slate-500 mt-1">
              {bookingEvent.venue}
            </p>

            <p className="text-blue-700 font-bold mt-3">
              ₹{bookingEvent.ticket_price} per ticket
            </p>

            <label className="block mt-5 mb-2 font-medium">
              Number of tickets
            </label>

            <input
              type="number"
              min="1"
              max={bookingEvent.seats_available}
              value={ticketCount}
              onChange={(e) => {
                const value = e.target.value;
                setTicketCount(value === '' ? '' : Number(value));
              }}
              className="border rounded-lg p-3 w-full"
            />

            <p className="text-sm text-slate-500 mt-2">
              Available seats: {bookingEvent.seats_available}
            </p>

            <div className="bg-slate-100 rounded-lg p-4 mt-5 flex justify-between">
              <span className="font-medium">Total Amount</span>
              <span className="text-xl font-bold text-blue-700">
                ₹{bookingEvent.ticket_price * (Number(ticketCount) || 0)}
              </span>
            </div>

            <button
              onClick={handleBooking}
              disabled={
                bookingLoading ||
                !Number.isInteger(Number(ticketCount)) ||
                Number(ticketCount) < 1 ||
                Number(ticketCount) > bookingEvent.seats_available
              }
              className="w-full mt-5 bg-green-600 hover:bg-green-700 disabled:bg-slate-300 text-white py-3 rounded-lg font-semibold"
            >
              {bookingLoading ? 'Booking...' : 'Confirm Booking'}
            </button>

            <button
              onClick={() => setBookingEvent(null)}
              disabled={bookingLoading}
              className="w-full mt-3 bg-slate-200 hover:bg-slate-300 py-3 rounded-lg"
            >
              Cancel
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default Events;
