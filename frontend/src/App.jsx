import './App.css';
import Diagram from './Diagram';
import DashboardPage from "./pages/DashboardPage";
import TemplatePage from "./pages/TemplatePage";
import HomeContainer from "./pages/HomeContainer";
import { BrowserRouter, Routes, Route } from 'react-router-dom';


export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<HomeContainer />} />
        <Route path="/diagram" element={<Diagram />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/templates" element={<TemplatePage />} />
      </Routes>
    </BrowserRouter>
  );
}
