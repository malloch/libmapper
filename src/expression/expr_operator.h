#ifndef __MPR_EXPR_OPERATOR_H__
#define __MPR_EXPR_OPERATOR_H__

typedef enum {
    OP_UNKNOWN = -1,
    OP_INCREMENT_PRE,
    OP_DECREMENT_PRE,
    OP_INCREMENT_POST,
    OP_DECREMENT_POST,
    OP_MULTIPLY,
    OP_DIVIDE,
    OP_MODULO,
    OP_ADD,
    OP_SUBTRACT,
    OP_LEFT_BIT_SHIFT,
    OP_RIGHT_BIT_SHIFT,
    OP_IS_GREATER_THAN_OR_EQUAL,
    OP_IS_GREATER_THAN,
    OP_IS_LESS_THAN_OR_EQUAL,
    OP_IS_LESS_THAN,
    OP_IS_EQUAL,
    OP_IS_NOT_EQUAL,
    OP_LOGICAL_AND,
    OP_LOGICAL_OR,
    OP_BITWISE_AND,
    OP_BITWISE_XOR,
    OP_BITWISE_OR,
    OP_LOGICAL_NOT,
    OP_PRIME,
    OP_NULL_COALESCE,
    OP_IF_ELSE,
    OP_IF,
    OP_IF_THEN_ELSE,
    N_OP
} expr_op_t;

typedef enum {
    NONE    = 0x0,
    ZERO    = 0x1,
    ONE     = 0x2,
    OPERAND = 0x4,
    ERROR   = 0x8
} optimizations;

static struct {
    const char *name;
    uint8_t arity;
    uint8_t precedence;
    uint8_t assignment;
    uint32_t optimize_const_ops;
} op_tbl[] = {
/*                            lhs:0   | rhs:0       | lhs:1       | rhs:1     */
    { "++",         1, 13, 0, ONE     | NONE    <<4 | NONE    <<8 | NONE    <<12 },
    { "--",         1, 13, 0, NONE    | NONE    <<4 | ZERO    <<8 | NONE    <<12 },
    { "++",         1, 13, 0, ONE     | NONE    <<4 | NONE    <<8 | NONE    <<12 },
    { "--",         1, 13, 0, NONE    | NONE    <<4 | ZERO    <<8 | NONE    <<12 },
    { "*",          2, 11, 1, ZERO    | ZERO    <<4 | OPERAND <<8 | OPERAND <<12 },
    { "/",          2, 11, 1, ZERO    | ERROR   <<4 | NONE    <<8 | OPERAND <<12 },
    { "%",          2, 11, 1, ZERO    | OPERAND <<4 | NONE    <<8 | NONE    <<12 },
    { "+",          2, 10, 1, OPERAND | OPERAND <<4 | NONE    <<8 | NONE    <<12 },
    { "-",          2, 10, 1, NONE    | OPERAND <<4 | NONE    <<8 | NONE    <<12 },
    { "<<",         2, 9,  1, ZERO    | OPERAND <<4 | NONE    <<8 | NONE    <<12 },
    { ">>",         2, 9,  1, ZERO    | OPERAND <<4 | NONE    <<8 | NONE    <<12 },
    { ">=",         2, 8,  0, NONE    | NONE    <<4 | NONE    <<8 | NONE    <<12 },
    { ">",          2, 8,  0, NONE    | NONE    <<4 | NONE    <<8 | NONE    <<12 },
    { "<=",         2, 8,  0, NONE    | NONE    <<4 | NONE    <<8 | NONE    <<12 },
    { "<",          2, 8,  0, NONE    | NONE    <<4 | NONE    <<8 | NONE    <<12 },
    { "==",         2, 7,  0, NONE    | NONE    <<4 | NONE    <<8 | NONE    <<12 },
    { "!=",         2, 7,  0, NONE    | NONE    <<4 | NONE    <<8 | NONE    <<12 },
    { "&&",         2, 3,  1, ZERO    | ZERO    <<4 | NONE    <<8 | NONE    <<12 },
    { "||",         2, 2,  1, OPERAND | OPERAND <<4 | ONE     <<8 | ONE     <<12 },
    { "&",          2, 6,  1, ZERO    | ZERO    <<4 | NONE    <<8 | NONE    <<12 },
    { "^",          2, 5,  1, OPERAND | OPERAND <<4 | NONE    <<8 | NONE    <<12 },
    { "|",          2, 4,  1, OPERAND | OPERAND <<4 | ONE     <<8 | ONE     <<12 },
    { "!",          1, 12, 0, ONE     | ONE     <<4 | ZERO    <<8 | ZERO    <<12 },
    { "'",          1, 13, 0, ZERO    | NONE    <<4 | ZERO    <<8 | NONE    <<12 },
    { "??",         2, 1,  0, OPERAND | NONE    <<4 | OPERAND <<8 | NONE    <<12 },
    /* TODO: handle optimization of ternary operator */
    { "?:",         2, 0,  0, NONE    | NONE    <<4 | NONE    <<8 | NONE    <<12 },
    { "?",          2, 0,  0, NONE    | NONE    <<4 | NONE    <<8 | NONE    <<12 },
    { "IFTHENELSE", 3, 0,  0, NONE    | NONE    <<4 | NONE    <<8 | NONE    <<12 },
};

int eop_is_int_only(expr_op_t op)
{
    switch (op) {
        case OP_LEFT_BIT_SHIFT:
        case OP_RIGHT_BIT_SHIFT:
        case OP_BITWISE_AND:
        case OP_BITWISE_XOR:
        case OP_BITWISE_OR: {
            return 1;
        }
        default:
            return 0;
    }
}

#endif /* __MPR_EXPR_OPERATOR_H__ */
