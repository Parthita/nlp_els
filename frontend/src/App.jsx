import { useStore } from './store/useStore';
import ConnectForm from './components/ConnectForm';
import TerminalView from './components/TerminalView';
import ModeSelector from './components/ModeSelector';

export default function App() {
  const mode = useStore((state) => state.mode);

  // Initial screen - choose mode
  if (!mode) {
    return <ModeSelector />;
  }

  // Builder mode or connected mode - show terminal
  if (mode === 'builder' || mode === 'connected') {
    return <TerminalView />;
  }

  return null;
}
