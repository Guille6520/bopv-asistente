// Tema «La Ventanilla»: oficina de funcionarios de la administración, con sellos (por defecto).
import { theme } from './copy.js';
import { createVentanilla } from './scene.js';

export default { ...theme, createScene: createVentanilla };
