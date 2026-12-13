/**
 * KalaDrishti Panchang API adapter.
 *
 * Presentation/integration only: this module does not calculate Panchang values,
 * choose an ayanamsha, infer sunrise, or apply regional conventions.
 *
 * The API contract is still a draft. Keep this adapter opt-in until Achintya
 * confirms the deployed endpoint and final response schema.
 */
(function (root) {
  'use strict';

  const DEFAULT_BASE_URL = '';
  const DEFAULT_TIMEOUT_MS = 12000;

  class PanchangApiError extends Error {
    constructor(message, code, details) {
      super(message);
      this.name = 'PanchangApiError';
      this.code = code || 'UNKNOWN';
      this.details = details || null;
    }
  }

  function isFiniteNumber(value) {
    return typeof value === 'number' && Number.isFinite(value);
  }

  function requireCoordinates(params) {
    if (!params || !isFiniteNumber(params.latitude) ||
        !isFiniteNumber(params.longitude)) {
      throw new PanchangApiError(
        'A valid latitude and longitude are required.',
        'INVALID_LOCATION'
      );
    }
    if (params.latitude < -90 || params.latitude > 90 ||
        params.longitude < -180 || params.longitude > 180) {
      throw new PanchangApiError(
        'The supplied coordinates are outside the valid range.',
        'INVALID_LOCATION'
      );
    }
  }

  function buildPanchangQuery(params) {
    requireCoordinates(params);
    if (!params.date || !/^\d{4}-\d{2}-\d{2}$/.test(params.date)) {
      throw new PanchangApiError('Date must use YYYY-MM-DD.', 'INVALID_DATE');
    }
    if (!params.timezone || typeof params.timezone !== 'string') {
      throw new PanchangApiError('An IANA timezone is required.', 'TIMEZONE_REQUIRED');
    }

    const query = new URLSearchParams({
      date: params.date,
      lat: String(params.latitude),
      lon: String(params.longitude),
      timezone: params.timezone
    });
    if (params.at) query.set('at', params.at);
    if (params.profileId) query.set('profile_id', params.profileId);
    return query.toString();
  }

  function validatePanchangResponse(payload) {
    if (!payload || typeof payload !== 'object' || Array.isArray(payload)) {
      throw new PanchangApiError('The Panchang service returned an invalid response.', 'INVALID_RESPONSE');
    }

    // Current and Udaya are intentionally independent fields. Never substitute
    // one for the other, even if one is absent.
    const current = payload.current && typeof payload.current === 'object'
      ? payload.current : null;
    const udaya = payload.udaya && typeof payload.udaya === 'object'
      ? payload.udaya : null;

    return {
      date: payload.date || null,
      timezone: payload.timezone || null,
      location: payload.location || null,
      current: current,
      udaya: udaya,
      sunrise: payload.sunrise || null,
      sunset: payload.sunset || null,
      transitions: Array.isArray(payload.transitions) ? payload.transitions : [],
      convention: payload.convention || null,
      warnings: Array.isArray(payload.warnings) ? payload.warnings : [],
      // Keep the original payload available for fields added by the backend.
      raw: payload
    };
  }

  async function getPanchang(params, options) {
    const settings = options || {};
    const baseUrl = settings.baseUrl !== undefined
      ? settings.baseUrl : DEFAULT_BASE_URL;
    const timeoutMs = settings.timeoutMs || DEFAULT_TIMEOUT_MS;
    const path = settings.path || '/api/v1/panchang';
    const query = buildPanchangQuery(params);
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), timeoutMs);

    try {
      const response = await fetch(baseUrl.replace(/\/$/, '') + path + '?' + query, {
        method: 'GET',
        headers: { Accept: 'application/json' },
        signal: controller.signal
      });

      if (!response.ok) {
        let detail = null;
        try { detail = await response.json(); } catch (_) { /* non-JSON error */ }
        throw new PanchangApiError(
          'Panchang data is currently unavailable (HTTP ' + response.status + ').',
          'HTTP_ERROR',
          detail
        );
      }

      let payload;
      try {
        payload = await response.json();
      } catch (_) {
        throw new PanchangApiError('The Panchang service returned unreadable data.', 'INVALID_JSON');
      }
      return validatePanchangResponse(payload);
    } catch (error) {
      if (error instanceof PanchangApiError) throw error;
      if (error && error.name === 'AbortError') {
        throw new PanchangApiError('The Panchang request timed out. Please try again.', 'TIMEOUT');
      }
      throw new PanchangApiError(
        'Could not connect to the Panchang service. Check your connection and try again.',
        'NETWORK_ERROR',
        error && error.message ? error.message : null
      );
    } finally {
      clearTimeout(timeout);
    }
  }

  const api = {
    getPanchang: getPanchang,
    validatePanchangResponse: validatePanchangResponse,
    buildPanchangQuery: buildPanchangQuery,
    PanchangApiError: PanchangApiError
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.KalaDrishtiPanchangApi = api;
})(typeof window !== 'undefined' ? window : globalThis);
