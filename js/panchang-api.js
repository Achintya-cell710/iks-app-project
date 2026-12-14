/**
 * KalaDrishti Panchang API v1 client.
 * Frontend transport and response mapping only; no Panchang calculations.
 */
(function (root) {
  'use strict';

  const DEFAULT_TIMEOUT_MS = 12000;
  const LIMBS = ['tithi', 'vara', 'nakshatra', 'yoga', 'karana'];

  class PanchangApiError extends Error {
    constructor(message, code, status, details) {
      super(message || 'Panchang service request failed.');
      this.name = 'PanchangApiError';
      this.code = code || 'UNKNOWN_ERROR';
      this.status = status || null;
      this.details = details || null;
    }
  }

  function validateRequest(params) {
    if (!params || !/^\d{4}-\d{2}-\d{2}$/.test(params.date || '') ||
        Number.isNaN(Date.parse(params.date + 'T00:00:00Z')) ||
        new Date(params.date + 'T00:00:00Z').toISOString().slice(0, 10) !== params.date) {
      throw new PanchangApiError('Date must be a valid calendar date in YYYY-MM-DD format.', 'INVALID_DATE', 400);
    }
    const lat = params.latitude, lon = params.longitude;
    if (typeof lat !== 'number' || !Number.isFinite(lat) || lat < -90 || lat > 90 ||
        typeof lon !== 'number' || !Number.isFinite(lon) || lon < -180 || lon > 180) {
      throw new PanchangApiError('Valid WGS84 latitude and longitude are required.', 'INVALID_COORDINATES', 400);
    }
    if (typeof params.timezone !== 'string' || !params.timezone.trim()) {
      throw new PanchangApiError('A valid IANA timezone is required.', 'INVALID_TIME_ZONE', 400);
    }
    try {
      new Intl.DateTimeFormat('en', { timeZone: params.timezone });
    } catch (_) {
      throw new PanchangApiError('A valid IANA timezone is required.', 'INVALID_TIME_ZONE', 400);
    }
    // Gate 2 v1 requires an explicit instant with a numeric UTC offset.
    if (typeof params.at !== 'string' ||
        !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?[+-]\d{2}:\d{2}$/.test(params.at) ||
        Number.isNaN(Date.parse(params.at))) {
      throw new PanchangApiError('The at parameter must be an ISO-8601 timestamp with an explicit numeric UTC offset.', 'INVALID_TIMESTAMP', 400);
    }
  }

  function buildQuery(params) {
    validateRequest(params);
    const query = new URLSearchParams({
      date: params.date,
      latitude: String(params.latitude),
      longitude: String(params.longitude),
      timezone: params.timezone
    });
    query.set('at', params.at);
    // Only send a profile when the user/application explicitly supplies one.
    if (params.profileId) query.set('profile_id', params.profileId);
    return query.toString();
  }

  function normaliseError(payload, status) {
    const error = payload && payload.error ? payload.error : {};
    return new PanchangApiError(
      error.message || ('Panchang service returned HTTP ' + status + '.'),
      error.code || 'HTTP_ERROR',
      status,
      error.details || null
    );
  }

  function validateLimb(value, fieldName) {
    if (value === null || value === undefined) return null;
    if (typeof value !== 'object' || Array.isArray(value) ||
        typeof value.index !== 'number' || typeof value.name !== 'string') {
      throw new PanchangApiError('Invalid ' + fieldName + ' limb object.', 'INVALID_RESPONSE', 200);
    }
    return value;
  }

  function validateResponse(payload) {
    if (!payload || typeof payload !== 'object' || Array.isArray(payload) ||
        payload.contract_version !== 'v1') {
      throw new PanchangApiError('Response does not match Panchang API contract v1.', 'INVALID_RESPONSE', 200);
    }
    if (!payload.current || !payload.udaya ||
        !payload.location || !payload.solar_events ||
        !payload.convention || !Array.isArray(payload.transitions) ||
        !Array.isArray(payload.warnings)) {
      throw new PanchangApiError('Panchang response is missing required v1 sections.', 'INVALID_RESPONSE', 200);
    }

    const current = {}, udaya = {};
    LIMBS.forEach(function (limb) {
      current[limb] = validateLimb(payload.current[limb], 'current.' + limb);
      udaya[limb] = validateLimb(payload.udaya[limb], 'udaya.' + limb);
    });

    return {
      contractVersion: payload.contract_version,
      date: payload.date,
      timezone: payload.timezone,
      location: payload.location,
      convention: payload.convention,
      solarEvents: payload.solar_events,
      current: { asOf: payload.current.as_of || null, limbs: current },
      udaya: { at: payload.udaya.at || null, limbs: udaya },
      transitions: payload.transitions,
      warnings: payload.warnings,
      // A calculation profile that is not approved must never be presented
      // as authoritative merely because the endpoint returned HTTP 200.
      isAuthoritative: payload.convention.status === 'approved' &&
        !!payload.convention.profile_id,
      raw: payload
    };
  }

  async function request(path, query, options) {
    const settings = options || {};
    const baseUrl = settings.baseUrl || '';
    const timeoutMs = settings.timeoutMs || DEFAULT_TIMEOUT_MS;
    const controller = new AbortController();
    const timer = setTimeout(function () { controller.abort(); }, timeoutMs);
    try {
      const response = await fetch(baseUrl.replace(/\/$/, '') + path + (query ? '?' + query : ''), {
        method: 'GET',
        headers: { Accept: 'application/json' },
        signal: controller.signal
      });
      let payload;
      try { payload = await response.json(); }
      catch (_) {
        throw new PanchangApiError('The service returned unreadable JSON.', 'INVALID_JSON', response.status);
      }
      if (!response.ok) throw normaliseError(payload, response.status);
      return payload;
    } catch (error) {
      if (error instanceof PanchangApiError) throw error;
      if (error && error.name === 'AbortError') {
        throw new PanchangApiError('The request timed out. Please try again.', 'REQUEST_TIMEOUT');
      }
      throw new PanchangApiError(
        'Could not connect to the Panchang service. Check your connection and try again.',
        'NETWORK_ERROR',
        null,
        error && error.message ? { cause: error.message } : null
      );
    } finally {
      clearTimeout(timer);
    }
  }

  async function getPanchang(params, options) {
    return validateResponse(await request('/api/v1/panchang', buildQuery(params), options));
  }

  async function getConventions(options) {
    const payload = await request('/api/v1/panchang/conventions', '', options);
    if (!payload || !Array.isArray(payload.profiles)) {
      throw new PanchangApiError('Convention response does not match the expected profile list.', 'INVALID_RESPONSE', 200);
    }
    return payload;
  }

  const api = {
    getPanchang: getPanchang,
    getConventions: getConventions,
    buildQuery: buildQuery,
    validateResponse: validateResponse,
    PanchangApiError: PanchangApiError
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.KalaDrishtiPanchangApi = api;
})(typeof window !== 'undefined' ? window : globalThis);
