from shipping.models import Shipment, TrackingEvent


class ShippingUiService:
    def list_shipments(self):
        return Shipment.objects.all().order_by('-id')

    def list_tracking(self, shipment):
        return TrackingEvent.objects.filter(shipment=shipment).order_by('occurred_at')
