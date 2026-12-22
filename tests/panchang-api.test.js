'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const api = require('../js/panchang-api.js');

const request = {
  date: '2026-12-13',
  latitude: 18.5204,
  longitude: 73.8567,
  timezone: 'Asia/Kolkata',
  at: '2026-12-13T17:21:00+05:30',
  profileId: 'test-profile'
};

function limb(index, name) {
  return {
    index, name, paksha: index <= 15 ? 'Shukla' : 'Krishna',
    starts_at: '2026-12-13T16:48:00+05:30',
    ends_at: '2026-12-14T16:48:00+05:30',
    is_active: true
  };
}

function response() {
  return {
    contract_version: 'v1',
    date: '2026-12-13',
    timezone: 'Asia/Kolkata',
    location: { latitude: 18.5204, longitude: 73.8567, location_label: 'Pune' },
    convention: { profile_id: null, status: 'unapproved' },
    solar_events: { sunrise: null, sunset: null, next_sunrise: null, source: null },
    current: {
      as_of: '2026-12-13T17:21:00+05:30',
      tithi: limb(5, 'Panchami'), vara: { index: 0, name: 'Sunday' },
      nakshatra: null, yoga: null, karana: null
    },
    udaya: {
      at: '2026-12-13T07:00:00+05:30',
      tithi: limb(4, 'Chaturthi'), vara: { index: 0, name: 'Sunday' },
      nakshatra: null, yoga: null, karana: null
    },
    transitions: [], warnings: []
  };
}

function mockFetch(status, payload) {
  global.fetch = async () => ({
    ok: status >= 200 && status < 300,
    status,
    json: async () => payload
  });
}

test('builds the exact frozen v1 query and encodes timezone and offset', () => {
  const query = new URLSearchParams(api.buildQuery(request));
  assert.equal(query.get('date'), request.date);
  assert.equal(query.get('latitude'), String(request.latitude));
  assert.equal(query.get('longitude'), String(request.longitude));
  assert.equal(query.get('timezone'), request.timezone);
  assert.equal(query.get('at'), request.at);
  assert.equal(query.get('profile_id'), request.profileId);
});

test('rejects invalid calendar dates', () => {
  assert.throws(() => api.buildQuery({ ...request, date: '2026-02-30' }), e => e.code === 'INVALID_DATE');
});

test('rejects invalid coordinates', () => {
  assert.throws(() => api.buildQuery({ ...request, latitude: 91 }), e => e.code === 'INVALID_COORDINATES');
  assert.throws(() => api.buildQuery({ ...request, longitude: NaN }), e => e.code === 'INVALID_COORDINATES');
});

test('rejects invalid IANA timezones', () => {
  assert.throws(() => api.buildQuery({ ...request, timezone: 'Mars/Olympus' }), e => e.code === 'INVALID_TIME_ZONE');
});

test('requires an explicit numeric UTC offset for at', () => {
  assert.throws(() => api.buildQuery({ ...request, at: '2026-12-13T17:21:00Z' }), e => e.code === 'INVALID_TIMESTAMP');
});

test('maps Current and Udaya independently and preserves null limbs', () => {
  const result = api.validateResponse(response());
  assert.equal(result.current.limbs.tithi.name, 'Panchami');
  assert.equal(result.udaya.limbs.tithi.name, 'Chaturthi');
  assert.equal(result.current.limbs.nakshatra, null);
  assert.equal(result.udaya.limbs.nakshatra, null);
  assert.equal(result.isAuthoritative, false);
});

test('rejects out-of-range or non-integer limb indexes', () => {
  const bad = response();
  bad.current.tithi.index = 31;
  assert.throws(() => api.validateResponse(bad), e => e.code === 'INVALID_RESPONSE');
  const fractional = response();
  fractional.udaya.karana = limb(2.5, 'Bava');
  assert.throws(() => api.validateResponse(fractional), e => e.code === 'INVALID_RESPONSE');
});

test('rejects malformed limb activity and timestamp fields', () => {
  const bad = response();
  bad.current.tithi.is_active = 'yes';
  assert.throws(() => api.validateResponse(bad), e => e.code === 'INVALID_RESPONSE');
  const badTime = response();
  badTime.udaya.at = 'tomorrow morning';
  assert.throws(() => api.validateResponse(badTime), e => e.code === 'INVALID_RESPONSE');
});

test('rejects malformed Vara weekday values', () => {
  const bad = response();
  bad.current.vara.index = 7;
  assert.throws(() => api.validateResponse(bad), e => e.code === 'INVALID_RESPONSE');
});

test('preserves structured 409 convention error', async () => {
  mockFetch(409, { error: { code: 'CONVENTION_NOT_APPROVED', message: 'No approved profile.', details: { status: 'unapproved' } } });
  await assert.rejects(api.getPanchang(request), e =>
    e.status === 409 && e.code === 'CONVENTION_NOT_APPROVED' && e.details.status === 'unapproved');
});

test('maps unreadable JSON to INVALID_JSON', async () => {
  global.fetch = async () => ({ ok: false, status: 502, json: async () => { throw new Error('bad json'); } });
  await assert.rejects(api.getPanchang(request), e => e.code === 'INVALID_JSON' && e.status === 502);
});

test('maps network failures to NETWORK_ERROR', async () => {
  global.fetch = async () => { throw new Error('offline'); };
  await assert.rejects(api.getPanchang(request), e => e.code === 'NETWORK_ERROR');
});

test('maps request aborts to REQUEST_TIMEOUT', async () => {
  global.fetch = (_url, options) => new Promise((_resolve, reject) => {
    options.signal.addEventListener('abort', () => {
      const error = new Error('aborted');
      error.name = 'AbortError';
      reject(error);
    }, { once: true });
  });
  await assert.rejects(api.getPanchang(request, { timeoutMs: 5 }), e => e.code === 'REQUEST_TIMEOUT');
});
