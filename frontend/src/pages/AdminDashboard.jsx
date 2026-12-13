
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import api from '../services/api';

const initialForm = {
  event_code: '',
  name: '',
  venue: '',
  category: 'concert',
  date_time: '',
  ticket_price: '',
  seats_available: '',
};

function formatDateForInput(date) {
  const value = new Date(date);

  const pad = (number) => String(number).padStart(2, '0');

  return `${value.getFullYear()}-${pad(value.getMonth() + 1)}-${pad(value.getDate())}T${pad(value.getHours())}:${pad(value.getMinutes())}`;
}

function getErrorMessage(err) {
  const detail = err.response?.data?.detail;

  if (typeof detail === 'string') return detail;

  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg).join(', ');
  }

  return 'Something went wrong. Please try again.';
}

function AdminDashboard() {
  const { logout } = useAuth();

  const [form, setForm] = useState(initialForm);
  const [events, setEvents] = useState([]);
  const [editingId, setEditingId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [loadingEvents, setLoadingEvents] = useState(true);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const fetchEvents = async () => {
    try {
      setLoadingEvents(true);
      const response = await api.get('/api/events');
      setEvents(response.data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoadingEvents(false);
    }
  };

  useEffect(() => {
    fetchEvents();
  }, []);

  const handleChange = (e) => {
    setForm({
      ...form,
      [e.target.name]: e.target.value,
    });
  };

  const resetForm = () => {
    setForm(initialForm);
    setEditingId(null);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    setLoading(true);
    setMessage('');
    setError('');

    try {
      const eventData = {
        ...form,
        date_time: form.date_time + ':00',
        ticket_price: Number(form.ticket_price),
        seats_available: Number(form.seats_available),
      };

      if (editingId) {
        const response = await api.put(
          `/api/events/${editingId}`,
          eventData
        );

        setMessage(`Event "${response.data.name}" updated successfully!`);
      } else {
        const response = await api.post('/api/events', eventData);

        setMessage(`Event "${response.data.name}" created successfully!`);
      }

      resetForm();
      await fetchEvents();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (event) => {
    setEditingId(event.id);

    setForm({
      event_code: event.event_code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      date_time: formatDateForInput(event.date_time),
      ticket_price: String(event.ticket_price),
      seats_available: String(event.seats_available),
    });

    setMessage('');
    setError('');

    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleDelete = async (event) => {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${event.name}"?`
    );

    if (!confirmed) return;

    setMessage('');
    setError('');

    try {
      await api.delete(`/api/events/${event.id}`);

      setMessage(`Event "${event.name}" deleted successfully!`);

      if (editingId === event.id) {
        resetForm();
      }

      await fetchEvents();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  const handleAddSeats = async (event) => {
    const answer = window.prompt(
      `How many seats do you want to add to "${event.name}"?`
    );

    if (answer === null) return;

    const seats = Number(answer);

    if (!Number.isSafeInteger(seats) || seats < 1) {
      setError('Please enter a valid whole number of seats (minimum 1).');
      return;
    }

    setMessage('');
    setError('');

    try {
      await api.post(`/api/events/${event.id}/add-seats`, {
        seats,
      });

      setMessage(`${seats} seats added to "${event.name}" successfully!`);

      await fetchEvents();
    } catch (err) {
      setError(getErrorMessage(err));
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
            EventEase Admin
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
            Admin Dashboard
          </h2>

          <p className="text-slate-500 mt-2">
            Create and manage your events, tickets and availability.
          </p>
        </div>

        {message && (
          <div className="bg-green-100 text-green-700 p-4 rounded-lg mb-5">
            {message}
          </div>
        )}

        {error && (
          <div className="bg-red-100 text-red-700 p-4 rounded-lg mb-5">
            {error}
          </div>
        )}

        {/* Create / Edit Event Form */}
        <div className="bg-white rounded-2xl shadow-sm p-6 md:p-8 mb-10">
          <h3 className="text-xl font-bold text-slate-800 mb-6">
            {editingId ? 'Edit Event' : 'Create New Event'}
          </h3>

          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label className="block text-sm font-medium mb-2">
                Event Code
              </label>
              <input
                type="text"
                name="event_code"
                value={form.event_code}
                onChange={handleChange}
                placeholder="Example: EVT-002"
                maxLength="50"
                required
                className="w-full border border-slate-300 rounded-lg px-4 py-3"
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">
                Event Name
              </label>
              <input
                type="text"
                name="name"
                value={form.name}
                onChange={handleChange}
                placeholder="Enter event name"
                maxLength="200"
                required
                className="w-full border border-slate-300 rounded-lg px-4 py-3"
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">
                Venue
              </label>
              <input
                type="text"
                name="venue"
                value={form.venue}
                onChange={handleChange}
                placeholder="Enter venue"
                maxLength="200"
                required
                className="w-full border border-slate-300 rounded-lg px-4 py-3"
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">
                Category
              </label>
              <select
                name="category"
                value={form.category}
                onChange={handleChange}
                required
                className="w-full border border-slate-300 rounded-lg px-4 py-3"
              >
                <option value="concert">Concert</option>
                <option value="conference">Conference</option>
                <option value="sports">Sports</option>
                <option value="theatre">Theatre</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">
                Event Date & Time
              </label>
              <input
                type="datetime-local"
                name="date_time"
                value={form.date_time}
                onChange={handleChange}
                required
                className="w-full border border-slate-300 rounded-lg px-4 py-3"
              />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              <div>
                <label className="block text-sm font-medium mb-2">
                  Ticket Price (₹)
                </label>
                <input
                  type="number"
                  name="ticket_price"
                  value={form.ticket_price}
                  onChange={handleChange}
                  placeholder="499"
                  min="0"
                  step="0.01"
                  required
                  className="w-full border border-slate-300 rounded-lg px-4 py-3"
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">
                  Available Seats
                </label>
                <input
                  type="number"
                  name="seats_available"
                  value={form.seats_available}
                  onChange={handleChange}
                  placeholder="100"
                  min="0"
                  step="1"
                  required
                  className="w-full border border-slate-300 rounded-lg px-4 py-3"
                />
              </div>
            </div>

            <div className="flex flex-col sm:flex-row gap-3">
              <button
                type="submit"
                disabled={loading}
                className="flex-1 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-400 text-white font-semibold py-3 rounded-lg"
              >
                {loading
                  ? 'Please wait...'
                  : editingId
                    ? 'Update Event'
                    : 'Create Event'}
              </button>

              {editingId && (
                <button
                  type="button"
                  onClick={resetForm}
                  className="bg-slate-200 hover:bg-slate-300 text-slate-700 font-semibold px-6 py-3 rounded-lg"
                >
                  Cancel Edit
                </button>
              )}
            </div>
          </form>
        </div>

        {/* Event Management Table */}
        <div className="bg-white rounded-2xl shadow-sm p-6 md:p-8">
          <div className="flex justify-between items-center mb-6">
            <div>
              <h3 className="text-xl font-bold text-slate-800">
                Manage Events
              </h3>
              <p className="text-slate-500 text-sm mt-1">
                View, edit, delete and add seats to events.
              </p>
            </div>

            <button
              onClick={fetchEvents}
              className="bg-slate-100 hover:bg-slate-200 text-slate-700 px-4 py-2 rounded-lg"
            >
              Refresh
            </button>
          </div>

          {loadingEvents ? (
            <p className="text-center py-8 text-slate-500">
              Loading events...
            </p>
          ) : events.length === 0 ? (
            <p className="text-center py-8 text-slate-500">
              No upcoming events found.
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left min-w-[850px]">
                <thead>
                  <tr className="border-b text-slate-500 text-sm">
                    <th className="py-3 px-3">Event</th>
                    <th className="py-3 px-3">Venue</th>
                    <th className="py-3 px-3">Date & Time</th>
                    <th className="py-3 px-3">Price</th>
                    <th className="py-3 px-3">Seats</th>
                    <th className="py-3 px-3">Actions</th>
                  </tr>
                </thead>

                <tbody>
                  {events.map((event) => (
                    <tr key={event.id} className="border-b last:border-0">
                      <td className="py-4 px-3">
                        <strong className="block text-slate-800">
                          {event.name}
                        </strong>
                        <span className="text-xs text-slate-500">
                          {event.event_code} · {event.category}
                        </span>
                      </td>

                      <td className="py-4 px-3 text-sm">
                        {event.venue}
                      </td>

                      <td className="py-4 px-3 text-sm whitespace-nowrap">
                        {formatDate(event.date_time)}
                      </td>

                      <td className="py-4 px-3 font-semibold">
                        ₹{event.ticket_price}
                      </td>

                      <td className="py-4 px-3 font-semibold">
                        {event.seats_available}
                      </td>

                      <td className="py-4 px-3">
                        <div className="flex flex-wrap gap-2">
                          <button
                            onClick={() => handleEdit(event)}
                            className="bg-blue-100 hover:bg-blue-200 text-blue-700 px-3 py-2 rounded-lg text-sm"
                          >
                            Edit
                          </button>

                          <button
                            onClick={() => handleAddSeats(event)}
                            className="bg-green-100 hover:bg-green-200 text-green-700 px-3 py-2 rounded-lg text-sm"
                          >
                            Add Seats
                          </button>

                          <button
                            onClick={() => handleDelete(event)}
                            className="bg-red-100 hover:bg-red-200 text-red-700 px-3 py-2 rounded-lg text-sm"
                          >
                            Delete
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default AdminDashboard;
