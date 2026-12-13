
import api from './api';

export const getMyBookings = async () => {
  const response = await api.get('/api/bookings/me');
  return response.data;
};

export const cancelBooking = async (bookingId) => {
  const response = await api.post(
    `/api/bookings/${bookingId}/cancel`
  );
  return response.data;
};
