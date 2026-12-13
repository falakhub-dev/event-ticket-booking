
import api from './api';

export const getEvents = async () => {
  const response = await api.get('/api/events');
  return response.data;
};

export const searchEvents = async (filters) => {
  const response = await api.get('/api/events/search', {
    params: filters,
  });
  return response.data;
};

export const bookEvent = async (eventId, tickets) => {
  const response = await api.post(
    `/api/events/${eventId}/book`,
    { tickets }
  );
  return response.data;
};
