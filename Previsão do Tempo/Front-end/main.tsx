import React, { useState } from "react";
import ReactDOM from "react-dom/client";

function App() {
  const [city, setCity] = useState("");
  const [weather, setWeather] = useState<any>(null);

  async function handleSearch() {
    if (!city) return;

    const response = await fetch(`http://localhost:5000/weather?city=${city}`);
    const data = await response.json();

    setWeather(data);
  }

  return (
    <div className="container">
      <h1>Previsão do Tempo</h1>

      <input
        type="text"
        placeholder="Digite a cidade"
        value={city}
        onChange={(e) => setCity(e.target.value)}
      />

      <button onClick={handleSearch}>
        Buscar
      </button>

      {weather && (
        <div className="weather">
          <p>Cidade: {weather.city}</p>
          <p>Temperatura: {weather.temp}°C</p>
          <p>Clima: {weather.description}</p>
        </div>
      )}
    </div>
  );
}

ReactDOM.createRoot(
  document.querySelector("#root")!
).render(<App />);