"""Camera overlay labels shared by Python 2.7 and Python 3 camera backends."""
import math
import numbers


def milliseconds(value):
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        return None
    if math.isnan(value) or math.isinf(value) or value < 0:
        return None
    return '%.1f' % value


def latency_lines(status):
    """Return at most seven lines; never show an old session as a new command."""
    if not isinstance(status, dict):
        return ['Camera -> node: waiting']
    latency = status.get('latency')
    if not isinstance(latency, dict):
        return ['Camera -> node: waiting']
    if latency.get('session', status.get('session')) != status.get('session'):
        return ['Camera -> node: waiting']
    source = latency.get('timing_source', 'recognition')
    title = 'Publish' if source == 'publish' else 'Camera'
    lines = [title + ' -> node (wall ms)',
             'Trial %s | RX %s/%s | net: sim ms' %
             (latency.get('trial', '-'), latency.get('received', 0),
              latency.get('expected', '-'))]
    nodes = latency.get('nodes') or {}
    if not isinstance(nodes, dict):
        return lines
    for node_id in range(3, 8):
        node = nodes.get(str(node_id))
        if not isinstance(node, dict):
            continue
        if node.get('received'):
            elapsed = milliseconds(node.get('camera_to_node_ms'))
            label = elapsed if elapsed is not None else 'received; time n/a'
            network = milliseconds(node.get('network_ms'))
            if network is not None:
                label += ' | net ' + network
            if latency.get('complete') and not node.get('confirmed'):
                label += ' (no ACK)'
        elif latency.get('complete') or node.get('timeout'):
            label = 'TIMEOUT'
        else:
            label = 'pending'
        lines.append('L%d: %s' % (node_id - 2, label))
    return lines
