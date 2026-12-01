public class Main {
    public static void main(String[] args) {

    }

    private static void Ranges() {
        System.out.println(Boolean.FALSE + " " + Boolean.TRUE);
        System.out.println(Byte.MAX_VALUE + " " + Byte.MAX_VALUE);
        System.out.println(Short.MAX_VALUE + " " + Short.MAX_VALUE);
        System.out.println(Integer.MAX_VALUE + " " + Integer.MAX_VALUE);
        System.out.println(Long.MIN_VALUE + " " + Long.MIN_VALUE);
        System.out.println(Float.MAX_VALUE + " " + Float.MAX_VALUE);
        System.out.println(Double.MAX_VALUE + " " + Double.MAX_VALUE);
        System.out.println(Character.MAX_VALUE + " " + Character.MAX_VALUE);
    }

    private static void BoxingUnboxing() {
        int a = 10;
        Integer aWrapper = Integer.valueOf(a);
        Integer aWrapper2 = a;

        int aUnboxed = aWrapper.intValue();
        int aUnboxed2 = aWrapper;
    }

    private static void TipuriDate() {
        // Primitive Types
        boolean isRunning = true;
        byte a = 10;
        short b = 20;
        int c = 30;
        long d = 40L;
        float e = 60.5f;
        double f = 60.5;
        char g = 'A';
        String h = "Hello, World!";

        // Referenced Types (Wrappers)
        Boolean IsRunning = true;
        Byte A = 10;
        Short B = 20;
        Integer C = 30;
        Long D = 40L;
        Float E = 60.5f;
        Double F = 60.5;
        Character G = 'A';
    }
}