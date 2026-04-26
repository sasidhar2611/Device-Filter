const CONFIG = {
    // Dynamic URL: Uses local for dev, and current host for production
    BASE_URL: window.location.hostname === '127.0.0.1' || window.location.hostname === 'localhost' 
              ? 'http://127.0.0.1:5005' 
              : window.location.origin
};
