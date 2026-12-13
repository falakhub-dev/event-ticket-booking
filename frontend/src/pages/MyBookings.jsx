
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { getMyBookings, cancelBooking } from '../services/bookingService';
import { useAuth } from '../context/AuthContext';

function MyBookings() {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const [cancellingId, setCancellingId] = useState(null);

  const { logout } = useAuth();

  const fetchBookings = async () => {
    try {
      setLoading(true);
      setError('');

      const data = await getMyBookings();
      setBookings(data);
    } catch (err) {
      setError(
        err.response?.data?.detail || 'Unable to load your bookings.'
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBookings();
  }, []);

  const handleCancel = async (booking) => {
    const confirmed = window.confirm(
      'Are you sure you want to cancel this booking?'
    );

    if (!confirmed) return;

    try {
      setCancellingId(booking.id);
      setError('');
      setMessage('');

      await cancelBooking(booking.id);

      setMessage(`Booking #${booking.id} cancelled successfully.`);
      await fetchBookings();
    } catch (err) {
      setError(
        err.response?.data?.detail || 'Unable to cancel this booking.'
      );
    } finally {
      setCancellingId(null);
    }
  };

  const formatDate = (date) => {
    return new Date(date).toLocaleString('en-IN', {
      dateStyle: 'medium',
      timeStyle: 'short',
    });
  };

  return (
    <div className="min-h-screen bg-slate-100">
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-6 py-5 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-blue-700">
            EventEase
          </h1>

          <div className="flex items-center gap-4">
            <Link
              to="/events"
              className="text-blue-700 font-medium hover:underline"
            >
              Events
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
            My Bookings
          </h2>

          <p className="text-slate-500 mt-2">
            View and manage your event ticket bookings.
          </p>
        </div>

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
            Loading your bookings...
          </p>
        )}

        {!loading && !error && bookings.length === 0 && (
          <div className="bg-white rounded-xl p-10 text-center shadow-sm">
            <h3 className="text-xl font-semibold text-slate-700">
              No bookings yet
            </h3>

            <p className="text-slate-500 mt-2">
              Your event bookings will appear here.
            </p>

            <Link
              to="/events"
              className="inline-block mt-5 bg-blue-600 hover:bg-blue-700 text-white px-5 py-3 rounded-lg"
            >
              Explore Events
            </Link>
          </div>
        )}

        {!loading && bookings.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {bookings.map((booking) => {
              const isConfirmed = booking.status === 'confirmed';

              return (
                <div
                  key={booking.id}
                  className="bg-white rounded-2xl shadow-sm p-6"
                >
                  <div className="flex justify-between items-center mb-4">
                    <span className="text-sm text-slate-500">
                      Booking #{booking.id}
                    </span>

                    <span
                      className={`text-xs font-semibold uppercase px-3 py-1 rounded-full ${
                        isConfirmed
                          ? 'bg-green-100 text-green-700'
                          : 'bg-red-100 text-red-700'
                      }`}
                    >
                      {booking.status}
                    </span>
                  </div>

                  <h3 className="text-xl font-bold text-slate-800">
                    Event #{booking.event_id}
                  </h3>

                  <div className="border-t mt-5 pt-5 space-y-3">
                    <div className="flex justify-between">
                      <span className="text-slate-500">Tickets</span>
                      <strong>{booking.tickets}</strong>
                    </div>

                    <div className="flex justify-between">
                      <span className="text-slate-500">Total Price</span>
                      <strong className="text-blue-700">
                        ₹{booking.total_price}
                      </strong>
                    </div>

                    <div className="flex justify-between gap-4">
                      <span className="text-slate-500">
                        Booking Date
                      </span>
                      <span className="text-right text-sm">
                        {formatDate(booking.booking_datetime)}
                      </span>
                    </div>
                  </div>

                  {isConfirmed && (
                    <button
                      onClick={() => handleCancel(booking)}
                      disabled={cancellingId === booking.id}
                      className="w-full mt-6 bg-red-500 hover:bg-red-600 disabled:bg-slate-300 text-white py-3 rounded-lg font-semibold"
                    >
                      {cancellingId === booking.id
                        ? 'Cancelling...'
                        : 'Cancel Booking'}
                    </button>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </main>
    </div>
  );
}

export default MyBookings;
