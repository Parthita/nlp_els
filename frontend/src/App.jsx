import { useStore } from './store/useStore';
import ConnectForm from './components/ConnectForm';
import TerminalView from './components/TerminalView';

export default function App() {
  const isConnected = useStore((state) => state.isConnected);
  
  return isConnected ? <TerminalView /> : <ConnectForm />;
}