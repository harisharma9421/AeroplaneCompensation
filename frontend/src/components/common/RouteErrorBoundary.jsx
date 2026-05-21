import { Component } from "react";
import { Link } from "react-router-dom";
import { AlertTriangle, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/button";
import GlassCard from "@/components/common/GlassCard";

export default class RouteErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { error: null };
  }

  static getDerivedStateFromError(error) {
    return { error };
  }

  componentDidCatch(error) {
    console.error("Route render error:", error);
  }

  handleRetry = () => {
    this.setState({ error: null });
    window.location.reload();
  };

  render() {
    if (this.state.error) {
      return (
        <div className="container grid min-h-[50vh] place-items-center py-16">
          <GlassCard hover={false} className="max-w-md p-8 text-center">
            <AlertTriangle className="mx-auto h-10 w-10 text-amber-400" />
            <h2 className="mt-4 text-lg font-semibold">Page failed to load</h2>
            <p className="mt-2 text-sm text-muted-foreground">
              The dev server may have restarted or a module failed to load. Refresh the page.
            </p>
            <p className="mt-2 font-mono text-xs text-muted-foreground">
              {this.state.error?.message || "Unknown error"}
            </p>
            <div className="mt-6 flex flex-wrap justify-center gap-2">
              <Button onClick={this.handleRetry}>
                <RefreshCw className="h-4 w-4" /> Reload
              </Button>
              <Button variant="outline" asChild>
                <Link to="/dashboard">Back to dashboard</Link>
              </Button>
            </div>
          </GlassCard>
        </div>
      );
    }
    return this.props.children;
  }
}
