import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";
 
// Monte l'application React dans la div#root définie dans index.html
createRoot(document.getElementById("root")).render(
  <StrictMode>
    <App />
  </StrictMode>
);
 